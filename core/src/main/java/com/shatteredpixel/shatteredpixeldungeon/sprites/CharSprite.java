/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.DarkBlock;
import com.shatteredpixel.shatteredpixeldungeon.effects.EmoIcon;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.GlowBlock;
import com.shatteredpixel.shatteredpixeldungeon.effects.IceBlock;
import com.shatteredpixel.shatteredpixeldungeon.effects.ShieldHalo;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.effects.TorchHalo;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SnowParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.CharHealthIndicator;
import com.watabou.glwrap.Matrix;
import com.watabou.glwrap.Vertexbuffer;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.MovieClip;
import com.watabou.noosa.NoosaScript;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.noosa.tweeners.PosTweener;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.RectF;
import com.watabou.utils.Random;

import java.nio.Buffer;
import java.util.HashSet;

public class CharSprite extends MovieClip implements Tweener.Listener, MovieClip.Listener {
	
	// Color constants for floating text
	public static final int DEFAULT		= 0xFFFFFF;
	public static final int POSITIVE	= 0x00FF00;
	public static final int NEGATIVE	= 0xFF0000;
	public static final int WARNING		= 0xFF8800;
	public static final int NEUTRAL		= 0xFFFF00;
	
	public static final float DEFAULT_MOVE_INTERVAL = 0.1f;
	private static float moveInterval = DEFAULT_MOVE_INTERVAL;
	private static final float FLASH_INTERVAL	= 0.05f;

	//the amount the sprite is raised from flat when viewed in a raised perspective
	protected float perspectiveRaise    = 6 / 16f; //6 pixels

	//the width and height of the shadow are a percentage of sprite size
	//offset is the number of pixels the shadow is moved down or up (handy for some animations)
	protected boolean renderShadow  = false;
	protected float shadowWidth     = 1.2f;
	protected float shadowHeight    = 0.25f;
	protected float shadowOffset    = 0.25f;

	public boolean visibleOutOfFFOV = false;

	public enum State {
		BURNING, LEVITATING, INVISIBLE, PARALYSED, FROZEN, ILLUMINATED, CHILLED, DARKENED, MARKED, HEALING, SHIELDED, HEARTS, GLOWING, AURA,
		BLOODSTAINED //모드: 뱀파이어 궁극기 '혈검 개방'의 핏빛 낙인 — 몸이 붉게 물듦 (맨 끝에 둠)
	}
	
	protected Animation idle;
	protected Animation run;
	protected Animation attack;
	protected Animation operate;
	protected Animation zap;
	protected Animation die;
	
	protected Callback animCallback;
	
	protected PosTweener motion;
	
	protected Emitter burning;
	protected Emitter chilled;
	protected Emitter marked;
	protected Emitter levitation;
	protected Emitter healing;
	protected Emitter hearts;
	
	protected IceBlock iceBlock;
	protected DarkBlock darkBlock;
	//모드: 핏빛 낙인으로 붉게 물든 상태. 따로 기즈모를 두지 않고 update() 끝에서 물들임 —
	//  파멸(어둡게)·빙결(얼음) 기즈모는 스프라이트보다 나중에 갱신되므로 그쪽이 이기고, 맞아서 번쩍이는 동안은 물들이지 않음
	protected boolean bloodstained = false;
	protected GlowBlock glowBlock;
	protected TorchHalo light;
	protected ShieldHalo shield;
	protected AlphaTweener invisible;
	protected Flare aura;
	
	protected EmoIcon emo;
	protected CharHealthIndicator health;

	private Tweener jumpTweener;
	private Callback jumpCallback;

	protected float flashTime = 0;
	
	protected boolean sleeping = false;

	public Char ch;

	//used to prevent the actor associated with this sprite from acting until movement completes
	public volatile boolean isMoving = false;
	
	public CharSprite() {
		super();
		listener = this;
	}
	
	@Override
	public void play(Animation anim) {
		//Shouldn't interrupt the dying animation
		if (curAnim == null || curAnim != die) {
			super.play(anim);
		}
	}
	
	//intended to be used for placing a character in the game world
	public void link( Char ch ) {
		linkVisuals( ch );
		
		this.ch = ch;
		ch.sprite = this;
		
		place( ch.pos );
		turnTo( ch.pos, Random.Int( Dungeon.level.length() ) );
		renderShadow = true;
		
		if (ch != Dungeon.hero) {
			if (health == null) {
				health = new CharHealthIndicator(ch);
			} else {
				health.target(ch);
			}
		}

		ch.updateSpriteState();
	}

	@Override
	public void destroy() {
		super.destroy();
		if (ch != null && ch.sprite == this){
			ch.sprite = null;
		}
	}

	// ───── 모드: 실제 몸이 차지하는 자리
	//새로 넣은 직업·소환수·보스는 무기를 휘두르거나 이펙트가 들어갈 자리까지 칸이 넓음. 보호막·파티클·체력바·상태 아이콘이
	// 칸 크기를 쓰면 몸보다 훨씬 커지거나 떨어져 보이므로, 가만히 선 첫 장에서 칠해진 칸을 재서 그 크기를 씀.
	// 칸에 딱 맞게 그린 원작 그림은 예전 값(칸 전체) 그대로
	private static final java.util.WeakHashMap<com.watabou.gltextures.SmartTexture, java.util.HashMap<String, RectF>> BODIES = new java.util.WeakHashMap<>();
	private Animation bodyOf;
	private RectF body;     //칸 안에서의 자리 (배율 적용 전 픽셀), null이면 칸 전체

	//늘 몸을 재야 하는 그림: 줄여 그리는 정밀 도트 (소환수는 모두 — SummonSprite)
	protected boolean measured(){
		return scale.x < 1f;
	}

	private RectF body(){
		if (idle == null || idle.frames == null || idle.frames.length == 0 || texture == null) return null;
		if (bodyOf != idle){
			bodyOf = idle;
			body = null;
			try {
				body = placed( measure( texture, idle.frames[0] ) );
				//원작처럼 1배로 그린 그림은 작은 칸이거나 여백이 별로 없으면 칸 전체를 그대로 씀
				if (body != null && !measured() && (width <= 18 && height <= 18 || body.width() * body.height() >= width * height * 0.55f)) body = null;
			} catch (Exception e){
				body = null;
			}
		}
		return body;
	}

	//빈 둘레를 잘라 묶은 그림이면 그 장이 칸 안에서 놓이는 자리 (보통은 null)
	protected PointF frameOrigin( RectF f ){
		return null;
	}

	private RectF placed( RectF b ){
		PointF o = b == null ? null : frameOrigin( idle.frames[0] );
		return o == null ? b : new RectF( b.left + o.x, b.top + o.y, b.right + o.x, b.bottom + o.y );
	}

	private static synchronized RectF measure( com.watabou.gltextures.SmartTexture tx, RectF uv ){
		if (tx.bitmap == null) return null;
		java.util.HashMap<String, RectF> map = BODIES.get( tx );
		if (map == null) BODIES.put( tx, map = new java.util.HashMap<>() );
		int l = Math.round( uv.left * tx.width ), t = Math.round( uv.top * tx.height ), r = Math.round( uv.right * tx.width ), b = Math.round( uv.bottom * tx.height );
		if (l > r){ int q = l; l = r; r = q; }
		String key = l + "," + t + "," + r + "," + b;
		if (map.containsKey( key )) return map.get( key );
		int x0 = r, y0 = b, x1 = l, y1 = t;
		for (int y = t; y < b; y++){
			for (int x = l; x < r; x++){
				if ((tx.getPixel( x, y ) >>> 24) > 40){
					if (x < x0) x0 = x;
					if (x >= x1) x1 = x + 1;
					if (y < y0) y0 = y;
					if (y >= y1) y1 = y + 1;
				}
			}
		}
		RectF res = x1 > x0 && y1 > y0 ? new RectF( x0 - l, y0 - t, x1 - l, y1 - t ) : null;
		map.put( key, res );
		return res;
	}

	//가만히 선 첫 장에서 칠해진 칸 (여백이 적은 그림이라도 잼 — 창에 크게 보여 줄 때)
	public RectF inkBox(){
		try {
			return idle == null || idle.frames == null || idle.frames.length == 0 || texture == null ? null : placed( measure( texture, idle.frames[0] ) );
		} catch (Exception e){
			return null;
		}
	}

	//칸에 여백이 많은 그림인지
	public boolean looseFrame(){
		return body() != null;
	}

	public float bodyWidth(){
		RectF b = body();
		return b == null ? width() : b.width() * scale.x;
	}

	public float bodyHeight(){
		RectF b = body();
		return b == null ? height() : b.height() * scale.y;
	}

	//칸 가운데(= 서 있는 타일 가운데)를 기준으로 한 몸의 왼쪽 끝. 좌우로 돌아서도 흔들리지 않게 가운데에 맞춤
	public float bodyLeft(){
		return x + (width() - bodyWidth()) / 2f;
	}

	public float bodyTop(){
		RectF b = body();
		return b == null ? y : y + b.top * scale.y;
	}

	public PointF bodyCenter(){
		return new PointF( x + width() / 2f, bodyTop() + bodyHeight() / 2f );
	}

	//used for just updating a sprite based on a given character, not linking them or placing in the game
	public void linkVisuals( Char ch ){
		//do nothing by default
	}
	
	public PointF worldToCamera( int cell ) {
		
		final int csize = DungeonTilemap.SIZE;
		
		return new PointF(
			PixelScene.align(Camera.main, ((cell % Dungeon.level.width()) + 0.5f) * csize - width() * 0.5f),
			PixelScene.align(Camera.main, ((cell / Dungeon.level.width()) + 1.0f) * csize - height() - csize * perspectiveRaise)
		);
	}
	
	public void place( int cell ) {
		point( worldToCamera( cell ) );
	}

	//모드: 그림만 빌려 쓸 때 (PhantomRun)
	public Animation gait(){ return run != null ? run : idle; }
	public Animation strike(){ return attack != null ? attack : gait(); }
	public Animation rest(){ return idle; }

	//모드: 동료의 등에 탄 만큼 몸을 띄움 (테이머 '맹수 기승'). 픽셀, 0이면 원래대로
	private float lifted = 0;
	public void lift( float pixels ){
		perspectiveRaise += (pixels - lifted) / DungeonTilemap.SIZE;
		lifted = pixels;
		if (ch != null){
			interruptMotion();
			place( ch.pos );
		}
	}

	//모드: 탈것이 된 동료의 그림이 탄 이의 발밑을 따라다님
	public void carry( CharSprite rider ){
		x = rider.x + (rider.width() - width()) / 2f;
		y = rider.y + rider.height() + rider.lifted - height();
		flipHorizontal = rider.flipHorizontal;
		visible = rider.visible;
		Animation want = rider.isMoving ? run : idle;
		if (curAnim != want && !(curAnim == attack && !finished)) play( want );
	}
	
	public void showStatus( int color, String text, Object... args ) {
		showStatusWithIcon(color, text, FloatingText.NO_ICON, args);
	}

	public void showStatusWithIcon( int color, String text, int icon, Object... args ) {
		if (visible) {
			if (args.length > 0) {
				text = Messages.format( text, args );
			}
			float x = destinationCenter().x;
			//글자는 칸 꼭대기가 아니라 머리 위에서
			float y = destinationCenter().y - (center().y - bodyTop());
			int pos = DungeonTilemap.worldToTile(x, y + bodyHeight(), Dungeon.level.width());
			if (ch != null) {
				FloatingText.show( x, y, pos, text, color, icon, true );
			} else {
				FloatingText.show( x, y, -1, text, color, icon, true );
			}
		}
	}
	
	public void idle() {
		play(idle);
	}
	
	//모드: 걸음 — 게임 속도를 올려도 언제나 제 속도 (01-01, 사용자 요청). 돌진·도약·밀려남은 기술이라 함께 빨라짐
	protected static class Walk extends PosTweener {
		public Walk( CharSprite s, PointF to, float time ){ super( s, to, time ); }
		@Override
		public void update() { com.watabou.noosa.LockProbe.at( "Sprite", this );
			float e = Game.elapsed;
			Game.elapsed = e / GameScene.pace();
			try { super.update(); } finally { Game.elapsed = e; }
		}
	}

	//걷는 동안에는 발놀림도 제 속도
	@Override
	protected synchronized void updateAnimation() {
		if (isMoving && curAnim == run && GameScene.pace() > 1f) {
			float e = Game.elapsed;
			Game.elapsed = e / GameScene.pace();
			try { super.updateAnimation(); } finally { Game.elapsed = e; }
		} else {
			super.updateAnimation();
		}
	}

	public void move( int from, int to ) {
		turnTo( from , to );

		play( run );
		
		motion = new Walk( this, worldToCamera( to ), moveInterval );
		motion.listener = this;
		parent.add( motion );

		isMoving = true;
		
		if (visible && Dungeon.level.water[from] && ch != null && !ch.flying) {
			GameScene.ripple( from );
		}

	}
	
	public static void setMoveInterval( float interval){
		moveInterval = interval;
	}
	
	//returns where the center of this sprite will be after it completes any motion in progress
	public PointF destinationCenter(){
		PosTweener motion = this.motion;
		if (motion != null && motion.elapsed >= 0){
			//center()를 몸 가운데로 바꾼 그림도 같은 자리를 가리키게
			PointF c = center();
			return new PointF(motion.end.x + (c.x - x), motion.end.y + (c.y - y));
		} else {
			return center();
		}
	}
	
	public void interruptMotion() {
		if (motion != null) {
			motion.stop(false);
		}
	}
	
	public void attack( int cell ) {
		attack( cell, null );
	}
	
	public synchronized void attack( int cell, Callback callback ) {
		animCallback = callback;
		turnTo( ch.pos, cell );
		play( attack );
	}
	
	//모드: 휘두르는 동작만 보여 줌. attack( cell )은 동작이 끝나면 진짜 평타(Mob.onAttackComplete)까지 하므로, 이미 피해를 준 기술에는 이것을 씀
	public void swing( int cell ) {
		attack( cell, new Callback() {
			@Override
			public void call() { idle(); }
		} );
	}

	public void operate( int cell ) {
		operate( cell, null );
	}
	
	//모드: 몸짓만 함. operate(칸)은 동작이 끝나는 0.5초 뒤에 차례를 넘겨서, 그보다 늦게 터지는 기술이면
	// 터지기 전에 조작이 돌아오고, 자기 차례이던 적을 뒤늦게 쓰러뜨려 게임이 잠깐 멈췄음. 차례는 기술 쪽에서 넘길 것
	public void gesture( int cell ) {
		operate( cell, new Callback() {
			@Override
			public void call() {
				idle();
			}
		} );
	}

	public synchronized void operate( int cell, Callback callback ) {
		animCallback = callback;
		turnTo( ch.pos, cell );
		play( operate );
	}
	
	public void zap( int cell ) {
		zap( cell, null );
	}
	
	public synchronized void zap( int cell, Callback callback ) {
		animCallback = callback;
		turnTo( ch.pos, cell );
		play( zap );
	}
	
	public void turnTo( int from, int to ) {
		int fx = from % Dungeon.level.width();
		int tx = to % Dungeon.level.width();
		if (tx > fx) {
			flipHorizontal = false;
		} else if (tx < fx) {
			flipHorizontal = true;
		}
	}

	public void jump( int from, int to, Callback callback ) {
		float distance = Math.max( 1f, Dungeon.level.trueDistance( from, to ));
		jump( from, to, distance * 2, distance * 0.1f, callback );
	}

	public void jump( int from, int to, float height, float duration,  Callback callback ) {
		jumpCallback = callback;

		jumpTweener = new JumpTweener( this, worldToCamera( to ), height, duration );
		jumpTweener.listener = this;
		parent.add( jumpTweener );

		turnTo( from, to );
	}

	public void die() {
		sleeping = false;
		processStateRemoval( State.PARALYSED );
		play( die );

		hideEmo();
		
		if (health != null){
			health.killAndErase();
		}
	}
	
	public Emitter emitter() {
		Emitter emitter = GameScene.emitter();
		if (emitter != null){
			if (looseFrame()) emitter.pos( this, bodyLeft() - x, bodyTop() - y, bodyWidth(), bodyHeight() );
			else emitter.pos( this );
		}
		return emitter;
	}
	
	public Emitter centerEmitter() {
		Emitter emitter = GameScene.emitter();
		if (emitter != null) emitter.pos( center() );
		return emitter;
	}
	
	public Emitter bottomEmitter() {
		Emitter emitter = GameScene.emitter();
		if (emitter != null) emitter.pos( bodyLeft(), bodyTop() + bodyHeight(), bodyWidth(), 0 );   //배율이 있는 그림에서도 발밑에
		return emitter;
	}
	
	public void burst( final int color, int n ) {
		if (visible) {
			Splash.at( center(), color, n );
		}
	}
	
	public void bloodBurstA( PointF from, int damage ) {
		if (visible) {
			PointF c = center();
			int n = (int)Math.min( 9 * Math.sqrt( (double)damage / ch.HT ), 9 );
			Splash.at( c, PointF.angle( from, c ), 3.1415926f / 2, blood(), n );
		}
	}

	public int blood() {
		return 0xFFBB0000;
	}
	
	public void flash() {
		ra = ba = ga = 1f;
		flashTime = FLASH_INTERVAL;
	}

	private final HashSet<State> stateAdditions = new HashSet<>();

	public void add( State state ) {
		//instant as it just changes an animation property that will get read later
		if (state == State.PARALYSED){
			paused = true;
		} else {
			synchronized (State.class) { com.watabou.noosa.LockProbe.at( "State.class", State.class );
				stateRemovals.remove(state);
				stateAdditions.add(state);
			}
		}
	}

	private int auraColor = 0;
	private int auraRays = 0;

	//Aura needs color and ray count data too
	public void aura( int color, int nRays ){
		add(State.AURA);
		auraColor = color;
		auraRays = nRays;
	}

	protected synchronized void processStateAddition( State state ) {
		switch (state) {
			case BURNING:
				if (burning != null) burning.on = false;
				burning = emitter();
				burning.pour(FlameParticle.FACTORY, 0.06f);
				if (visible) {
					Sample.INSTANCE.play(Assets.Sounds.BURNING);
				}
				break;
			case LEVITATING:
				if (levitation != null) levitation.on = false;
				levitation = emitter();
				levitation.pour(Speck.factory(Speck.JET), 0.02f);
				break;
			case INVISIBLE:
				if (invisible != null) invisible.killAndErase();
				invisible = new AlphaTweener(this, 0.4f, 0.4f);
				if (parent != null) {
					parent.add(invisible);
				} else
					alpha(0.4f);
				break;
			case PARALYSED:
				paused = true;
				break;
			case FROZEN:
				if (iceBlock != null) iceBlock.killAndErase();
				iceBlock = IceBlock.freeze(this);
				break;
			case ILLUMINATED:
				if (light != null) light.putOut();
				GameScene.effect(light = new TorchHalo(this));
				break;
			case CHILLED:
				if (chilled != null) chilled.on = false;
				chilled = emitter();
				chilled.pour(SnowParticle.FACTORY, 0.1f);
				break;
			case DARKENED:
				if (darkBlock != null) darkBlock.killAndErase();
				darkBlock = DarkBlock.darken(this);
				break;
			case BLOODSTAINED:
				bloodstained = true;
				break;
			case MARKED:
				if (marked != null) marked.on = false;
				marked = emitter();
				marked.pour(ShadowParticle.UP, 0.1f);
				break;
			case HEALING:
				if (healing != null) healing.on = false;
				healing = emitter();
				healing.pour(Speck.factory(Speck.HEALING), 0.5f);
				break;
			case SHIELDED:
				if (shield != null) shield.killAndErase();
				GameScene.effect(shield = new ShieldHalo(this));
				break;
			case HEARTS:
				if (hearts != null) hearts.on = false;
				hearts = emitter();
				hearts.pour(Speck.factory(Speck.HEART), 0.5f);
				break;
			case GLOWING:
				if (glowBlock != null) glowBlock.killAndErase();
				glowBlock = GlowBlock.lighten(this);
				break;
			case AURA:
				if (aura != null)   aura.killAndErase();
				float size = Math.max(bodyWidth(), bodyHeight());
				size = Math.max(size+4, 16);
				aura = new Flare(auraRays, size);
				aura.angularSpeed = 90;
				aura.color(auraColor, true);
				aura.visible = visible;

				if (parent != null) {
					aura.show(this, 0);
				}
				break;
		}
	}

	private final HashSet<State> stateRemovals = new HashSet<>();

	public void remove( State state ) {
		//instant as it just changes an animation property that will get read later
		if (state == State.PARALYSED){
			paused = false;
		} else {
			synchronized (State.class) { com.watabou.noosa.LockProbe.at( "State.class", State.class );
				stateAdditions.remove(state);
				stateRemovals.add(state);
			}
		}
	}

	public void clearAura(){
		remove(State.AURA);
	}

	protected synchronized void processStateRemoval( State state ) {
		switch (state) {
			case BURNING:
				if (burning != null) {
					burning.on = false;
					burning = null;
				}
				break;
			case LEVITATING:
				if (levitation != null) {
					levitation.on = false;
					levitation = null;
				}
				break;
			case INVISIBLE:
				if (invisible != null) {
					invisible.killAndErase();
					invisible = null;
				}
				alpha(1f);
				break;
			case PARALYSED:
				paused = false;
				break;
			case FROZEN:
				if (iceBlock != null) {
					iceBlock.melt();
					iceBlock = null;
				}
				break;
			case ILLUMINATED:
				if (light != null) {
					light.putOut();
					light = null;
				}
				break;
			case CHILLED:
				if (chilled != null) {
					chilled.on = false;
					chilled = null;
				}
				break;
			case DARKENED:
				if (darkBlock != null) {
					darkBlock.lighten();
					darkBlock = null;
				}
				break;
			case BLOODSTAINED:
				if (bloodstained) {
					bloodstained = false;
					resetColor();
				}
				break;
			case MARKED:
				if (marked != null) {
					marked.on = false;
					marked = null;
				}
				break;
			case HEALING:
				if (healing != null) {
					healing.on = false;
					healing = null;
				}
				break;
			case SHIELDED:
				if (shield != null) {
					shield.putOut();
				}
				break;
			case HEARTS:
				if (hearts != null) {
					hearts.on = false;
					hearts = null;
				}
				break;
			case GLOWING:
				if (glowBlock != null){
					glowBlock.darken();
					glowBlock = null;
				}
				break;
			case AURA:
				if (aura != null){
					aura.killAndErase();
					aura = null;
				}
				break;
		}
	}
	
	@Override
	public void update() { com.watabou.noosa.LockProbe.at( "Sprite", this );
		if (paused && ch != null && curAnim != null && !curAnim.looped && !finished){
			//모드: 끝났다고 먼저 적고 알림. 알린 뒤에 적으면, 그사이 다음 차례가 시작한 새 동작까지 '끝남'이 되어 그 차례가 영영 끝나지 않는 수가 있었음
			synchronized (this) {
				Animation done = curAnim;
				finished = true;
				listener.onComplete( done );
			}
		}
		
		super.update();
		
		if (flashTime > 0 && (flashTime -= Game.elapsed) <= 0) {
			resetColor();
		}

		synchronized (State.class) { com.watabou.noosa.LockProbe.at( "State.class", State.class );
			for (State s : stateAdditions) {
				processStateAddition(s);
			}
			stateAdditions.clear();
			for (State s : stateRemovals) {
				processStateRemoval(s);
			}
			stateRemovals.clear();
		}

		if (burning != null) {
			burning.visible = visible;
		}
		if (levitation != null) {
			levitation.visible = visible;
		}
		if (iceBlock != null) {
			iceBlock.visible = visible;
		}
		if (light != null) {
			light.visible = visible;
		}
		if (chilled != null) {
			chilled.visible = visible;
		}
		if (darkBlock != null) {
			darkBlock.visible = visible;
		}
		if (marked != null) {
			marked.visible = visible;
		}
		if (healing != null) {
			healing.visible = visible;
		}
		if (hearts != null) {
			hearts.visible = visible;
		}
		//shield fx updates its own visibility
		if (aura != null) {
			if (aura.parent == null) {
				aura.show(this, 0);
			}
			aura.visible = visible;
			aura.point(bodyCenter());
		}
		if (glowBlock != null){
			glowBlock.visible =visible;
		}

		if (sleeping) {
			showSleep();
		} else {
			hideSleep();
		}
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo != null && emo.alive) {
				emo.visible = visible;
			}
		}

		//모드: 핏빛 낙인 — 짙은 적색으로 은은하게 맥박치며 물듦 (알파는 건드리지 않아 투명화와 겹쳐도 됨)
		if (bloodstained && flashTime <= 0) {
			float p = 0.5f + 0.5f * (float)Math.sin( Game.timeTotal * 4f );
			tint( 0.78f, 0.03f, 0.08f, 0.36f + 0.1f * p );
		}
	}
	
	@Override
	public void resetColor() {
		super.resetColor();
		if (invisible != null){
			alpha(0.4f);
		}
	}
	
	public void showSleep() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (!(emo instanceof EmoIcon.Sleep)) {
				if (emo != null) {
					emo.killAndErase();
				}
				emo = new EmoIcon.Sleep(this);
				emo.visible = visible;
			}
		}
		idle();
	}
	
	public void hideSleep() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo instanceof EmoIcon.Sleep) {
				emo.killAndErase();
				emo = null;
			}
		}
	}
	
	public void showAlert() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (!(emo instanceof EmoIcon.Alert)) {
				if (emo != null) {
					emo.killAndErase();
				}
				emo = new EmoIcon.Alert(this);
				emo.visible = visible;
			}
		}
	}
	
	public void hideAlert() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo instanceof EmoIcon.Alert) {
				emo.killAndErase();
				emo = null;
			}
		}
	}

	public void showInvestigate() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (!(emo instanceof EmoIcon.Investigate)) {
				if (emo != null) {
					emo.killAndErase();
				}
				emo = new EmoIcon.Investigate(this);
				emo.visible = visible;
			}
		}
	}

	public void hideInvestigate() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo instanceof EmoIcon.Investigate) {
				emo.killAndErase();
				emo = null;
			}
		}
	}
	
	public void showLost() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (!(emo instanceof EmoIcon.Lost)) {
				if (emo != null) {
					emo.killAndErase();
				}
				emo = new EmoIcon.Lost(this);
				emo.visible = visible;
			}
		}
	}
	
	public void hideLost() {
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo instanceof EmoIcon.Lost) {
				emo.killAndErase();
				emo = null;
			}
		}
	}

	public void hideEmo(){
		synchronized (EmoIcon.class) { com.watabou.noosa.LockProbe.at( "EmoIcon.class", EmoIcon.class );
			if (emo != null) {
				emo.killAndErase();
				emo = null;
			}
		}
	}
	
	@Override
	public void kill() {
		super.kill();
		
		hideEmo();
		
		for( State s : State.values()){
			processStateRemoval(s);
		}
		
		if (health != null){
			health.killAndErase();
		}
	}

	private float[] shadowMatrix = new float[16];

	@Override
	protected void updateMatrix() {
		super.updateMatrix();
		Matrix.copy(matrix, shadowMatrix);
		Matrix.translate(shadowMatrix,
				(width * (1f - shadowWidth)) / 2f,
				(height * (1f - shadowHeight)) + shadowOffset);
		Matrix.scale(shadowMatrix, shadowWidth, shadowHeight);
	}

	@Override
	public void draw() {
		if (texture == null || (!dirty && buffer == null))
			return;

		if (renderShadow) {
			if (dirty) {
				((Buffer)verticesBuffer).position(0);
				verticesBuffer.put(vertices);
				if (buffer == null)
					buffer = new Vertexbuffer(verticesBuffer);
				else
					buffer.updateVertices(verticesBuffer);
				dirty = false;
			}

			NoosaScript script = NoosaScript.get();

			texture.bind();

			script.camera(camera());

			updateMatrix();

			script.uModel.valueM4(shadowMatrix);
			script.lighting(
					0, 0, 0, am * .6f,
					0, 0, 0, aa * .6f);

			script.drawQuad(buffer);
		}

		super.draw();

	}

	@Override
	public void onComplete( Tweener tweener ) {
		if (tweener == jumpTweener) {

			if (visible && Dungeon.level.water[ch.pos] && !ch.flying) {
				GameScene.ripple( ch.pos );
			}
			if (jumpCallback != null) {
				jumpCallback.call();
			}
			GameScene.sortMobSprites();

		} else if (tweener == motion) {

			synchronized (this) {
				isMoving = false;

				motion.killAndErase();
				motion = null;
				if (ch != null) ch.onMotionComplete();

				GameScene.sortMobSprites();
				notifyAll();
			}

		}
	}

	@Override
	public synchronized void onComplete( Animation anim ) {
		
		if (animCallback != null) {
			Callback executing = animCallback;
			animCallback = null;
			executing.call();
		} else {
			
			if (anim == attack) {
				
				idle();
				ch.onAttackComplete();
				
			} else if (anim == operate) {
				
				idle();
				ch.onOperateComplete();
				
			}
			
		}
	}

	private static class JumpTweener extends Tweener {

		public CharSprite visual;

		public PointF start;
		public PointF end;

		public float height;

		public JumpTweener( CharSprite visual, PointF pos, float height, float time ) {
			super( visual, time );

			this.visual = visual;
			start = visual.point();
			end = pos;

			this.height = height;
		}

		@Override
		protected void updateValues( float progress ) {
			float hVal = -height * 4 * progress * (1 - progress);
			visual.point( PointF.inter( start, end, progress ).offset( 0, hVal ) );
			visual.shadowOffset = 0.25f - hVal*0.8f;
		}
	}
}
