/*
 * Shattered Pixel Dungeon 모드: 뽑기 결과 (카드 뒤집기 연출)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.GachaArt;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.EnergyParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.PurpleParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.watabou.noosa.ui.Component;
import com.watabou.utils.PointF;

import java.util.ArrayList;

//뽑기 결과: 카드가 한 장씩 뒤집히며 나옴. 카드 뒷면·뒤집힐 때 효과·번쩍이는 빛깔은 배너마다 다름(마스터는 붉은 비단·금판). 5성 카드는 뒤집히기 전에 금빛으로 떨리고, 뒤집힐 때 화면이 번쩍임
//카드를 누르면 남은 카드를 한꺼번에 뒤집고, 다 뒤집힌 뒤에 누르면 그 아이템의 정보를 보여 줌
public class WndGachaReveal extends Window {

	private static final int WIDTH_P = 150;
	private static final int WIDTH_L = 170;
	private static final int GAP = 4;
	private static final int COLS = 5;
	private static final float FLIP_TIME = 0.24f;

	private final WndGacha from;
	private final Gacha.Banner banner;
	private final int count;

	private final ArrayList<Card> cards = new ArrayList<>();
	private RenderedTextBlock hint;
	private RedButton btnOk, btnAgain;
	private ColorBlock flash;
	private float flashA = 0;

	private float time = 0;
	private int next = 0;
	private float nextAt = 0.35f;
	private boolean finished = false;
	private int width;
	private boolean shownReady;

	public WndGachaReveal( WndGacha from, Gacha.Banner banner, ArrayList<Gacha.Result> results ){
		super();
		useMasterSilk();
		this.from = from;
		this.banner = banner;
		this.count = results.size() >= 10 ? 10 : 1;

		width = Math.min( PixelScene.landscape() ? WIDTH_L : WIDTH_P, (int) PixelScene.uiCamera.width - 10 );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( banner.title() ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 1 );
		add( title );
		float pos = title.bottom() + 5;

		boolean single = results.size() == 1;
		float k = single ? 2f : 1f;
		int cw = Math.round( GachaArt.CARD_W * k ), ch = Math.round( GachaArt.CARD_H * k );
		int cols = single ? 1 : COLS;
		int rows = (results.size() + cols - 1) / cols;
		float gridTop = pos;
		for (int i = 0; i < results.size(); i++){
			int row = i / cols, col = i % cols;
			int inRow = Math.min( cols, results.size() - row * cols );
			float rowW = inRow * cw + (inRow - 1) * GAP;
			float x0 = (width - rowW) / 2f;
			Card c = new Card( results.get( i ), k );
			add( c );
			c.setRect( x0 + col * (cw + GAP), gridTop + row * (ch + GAP), cw, ch );
			cards.add( c );
		}
		pos = gridTop + rows * ch + (rows - 1) * GAP + 6;
		final float gridBottom = pos;

		//카드 위를 누르면: 연출 건너뛰기 / 정보 보기
		PointerArea touch = new PointerArea( 0, gridTop - 2, width, gridBottom - gridTop + 2 ){
			@Override
			protected void onClick( PointerEvent event ) {
				if (!finished){
					skipAll();
					return;
				}
				PointF p = WndGachaReveal.this.camera().screenToCamera( (int) event.current.x, (int) event.current.y );
				for (Card c : cards){
					if (c.inside( p.x, p.y )){
						GameScene.show( new WndInfoItem( c.shownItem() ) );
						return;
					}
				}
			}
		};
		add( touch );

		hint = PixelScene.renderTextBlock( Messages.get( this, "hint_skip" ), 6 );
		hint.hardlight( 0xAAAAAA );
		hint.maxWidth( width );
		hint.setPos( (width - hint.width()) / 2f, pos );
		add( hint );
		pos = hint.bottom() + 5;

		float half = (width - 2) / 2f;
		btnOk = new RedButton( Messages.get( this, "ok" ), 8 ){
			@Override
			protected void onClick() {
				hide();
			}
		};
		btnOk.setRect( 0, pos, half, 18 );
		add( btnOk );

		btnAgain = new RedButton( Messages.get( this, count >= 10 ? "again_ten" : "again_one" ), 8 ){
			@Override
			protected void onClick() {
				hide();
				WndGachaReveal.this.from.pullAgain( count );
			}
		};
		btnAgain.icon( GachaArt.chip() );
		btnAgain.setRect( half + 2, pos, half, 18 );
		add( btnAgain );
		pos = btnAgain.bottom();

		resize( width, (int) pos );

		flash = new ColorBlock( width, (int) pos, 0xFFFFFFFF );
		flash.alpha( 0 );
		add( flash );

		refreshAgain();
	}

	private void refreshAgain(){
		LuckyChips lc = Dungeon.hero.buff( LuckyChips.class );
		boolean ready = Dungeon.hero.ready && Dungeon.hero.isAlive();
		btnAgain.enable( lc != null && ready && lc.chips >= count );
		shownReady = ready;
	}

	private void skipAll(){
		for (; next < cards.size(); next++){
			cards.get( next ).start();
		}
		boolean five = false;
		for (Card c : cards){
			if (!c.revealed){
				c.revealNow( false );
				if (c.res.stars >= 5) five = true;
			}
		}
		if (five) bigReveal();
	}

	private void bigReveal(){
		flashA = 0.85f;
		flash.hardlight( flashColor() );
		Sample.INSTANCE.play( Assets.Sounds.BADGE );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.2f );
	}

	// ---- 배너별 연출 ----
	//5성 이상이 뒤집힐 때 화면이 번쩍이는 빛깔
	private int flashColor(){
		boolean m = Gacha.master();
		switch (banner){
			case CASINO:  return 0xFFE070;
			case AUCTION: return 0xFFF0B0;
			case STORM:   return m ? 0xFF6070 : 0xAEE0FF;
			case STEAM:   return 0xFFC080;
			case LIBRARY: return 0xD0A0FF;
			case ALIEN:   return 0x80F0FF;
			default:      return 0xFFFFFF;
		}
	}

	//5성 이상이 뒤집히기 전 카드 뒷면이 물드는 빛깔
	private int shimmerColor( int stars ){
		if (stars >= 6) return 0xFF6AD8;
		boolean m = Gacha.master();
		switch (banner){
			case STORM:   return m ? 0xFF5466 : 0x8AD0FF;
			case LIBRARY: return 0xC58CFF;
			case ALIEN:   return 0x60E8FF;
			case STEAM:   return 0xFFB060;
			default:      return 0xFFD45A;
		}
	}

	//카드가 뒤집힐 때 배너마다 다른 효과 (별이 많을수록 크게)
	private void flipFx( Card c ){
		int stars = c.res.stars;
		int n = stars >= 5 ? 14 : (stars == 4 ? 7 : 3);
		boolean big = stars >= 4;
		boolean m = Gacha.master();
		Emitter em = new Emitter();
		em.pos( c.left() + 2, c.top() + 2, c.width() - 4, c.height() - 4 );
		add( em );
		PointF center = new PointF( c.left() + c.width() / 2f, c.top() + c.height() / 2f );
		switch (banner){
			case CASINO:
				em.burst( Speck.factory( Speck.COIN ), n );
				if (big) Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.1f );
				break;
			case AUCTION:
				em.burst( Speck.factory( Speck.STAR ), n );
				if (big) Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.6f, 0.7f );   //경매 망치
				break;
			case STORM: {
				em.burst( SparkParticle.FACTORY, n );
				if (big){
					Lightning l = new Lightning( new PointF( center.x + (c.width() / 4f), 0 ), center, null );
					if (m) l.tint( 0xFF4050, 0.85f );
					add( l );
					Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.7f );
				}
				break;
			}
			case STEAM:
				em.burst( Speck.factory( Speck.STEAM ), n );
				if (big) Sample.INSTANCE.play( Assets.Sounds.PUFF, 0.8f, 0.9f );
				break;
			case LIBRARY:
				em.burst( PurpleParticle.BURST, n + 2 );
				if (big) Sample.INSTANCE.play( Assets.Sounds.READ, 0.8f, 1.1f );
				break;
			case ALIEN:
				em.burst( EnergyParticle.FACTORY, n + 2 );
				if (big){
					add( new Beam.LightRay( new PointF( center.x, 0 ), center ) );
					Sample.INSTANCE.play( Assets.Sounds.RAY, 0.6f, 1.3f );
				}
				break;
			default:
				em.burst( Speck.factory( Speck.LIGHT ), n );
				break;
		}
	}

	@Override
	public void update() {
		super.update();
		float e = Game.elapsed;
		time += e;

		while (next < cards.size() && time >= nextAt){
			Card c = cards.get( next );
			c.start();
			nextAt = time + (c.res.stars >= 5 ? (c.res.stars == 6 ? 1.3f : 0.95f) : 0.13f);
			next++;
		}

		if (!finished && next >= cards.size()){
			boolean all = true;
			for (Card c : cards) if (!c.revealed) { all = false; break; }
			if (all){
				finished = true;
				hint.text( Messages.get( this, "hint_info" ) );
				hint.setPos( (width - hint.width()) / 2f, hint.top() );
			}
		}

		if (flashA > 0){
			flashA = Math.max( 0, flashA - e * 2.2f );
			flash.alpha( flashA );
		}

		boolean ready = Dungeon.hero.ready && Dungeon.hero.isAlive();
		if (ready != shownReady) refreshAgain();
	}

	// ---- 카드 한 장 ----

	private class Card extends Component {

		final Gacha.Result res;
		final float k;

		private Image glow, back, face;
		private ItemSprite icon;
		private final ArrayList<Image> stars = new ArrayList<>();

		private float shimmer = -1;   //5성: 뒤집기 전 떨림 남은 시간
		private float t = -1;         //뒤집기 진행 (0~1)
		boolean revealed = false;
		private float age = 0;
		private float cx, cy;

		Card( Gacha.Result res, float k ){
			super();
			this.res = res;
			this.k = k;

			glow = GachaArt.cardGlow();
			glow.hardlight( Gacha.starColor( res.stars ) );
			glow.origin.set( glow.width / 2f, glow.height / 2f );
			glow.scale.set( k );
			glow.alpha( 0 );
			add( glow );

			back = GachaArt.cardBack( banner, Gacha.master() );
			back.origin.set( back.width / 2f, back.height / 2f );
			back.scale.set( k );
			add( back );

			face = GachaArt.cardFace( res.stars );
			face.origin.set( face.width / 2f, face.height / 2f );
			face.scale.set( k );
			face.visible = false;
			add( face );

			//아이템 그림은 뒤집히는 순간에 만듦 (ItemSprite는 스스로 visible을 켜서, 미리 만들어 두면 뒷면 위로 비침)

			for (int i = 0; i < res.stars; i++){
				Image s = GachaArt.star( res.stars, false );
				s.scale.set( k );
				s.visible = false;
				stars.add( s );
				add( s );
			}
		}

		Item shownItem(){
			return res.shown != null ? res.shown : res.item;
		}

		@Override
		protected void layout() {
			cx = x + width / 2f;
			cy = y + height / 2f;
			glow.x = cx - glow.width / 2f;
			glow.y = cy - glow.height / 2f;
			back.x = cx - back.width / 2f;
			back.y = cy - back.height / 2f;
			face.x = back.x;
			face.y = back.y;
			if (icon != null){
				icon.x = cx - icon.width / 2f;
				icon.y = cy - 3 * k - icon.height / 2f;
			}
			float sw = 5 * k;
			//6성은 별이 많아 더 겹쳐 놓음 (카드 너비 안에 들게)
			float ov = stars.size() >= 6 ? 2 * k : k;
			float total = stars.size() * sw - (stars.size() - 1) * ov;
			float sx = cx - total / 2f;
			for (Image s : stars){
				s.x = sx;
				s.y = cy + 8 * k;
				sx += sw - ov;
			}
		}

		void start(){
			if (shimmer >= 0 || t >= 0 || revealed) return;
			if (res.stars >= 5){
				shimmer = res.stars == 6 ? 1.0f : 0.6f;
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.2f );
			} else {
				t = 0;
			}
		}

		//뒤집힌 면이 나타나는 순간
		private void showFace( boolean sound ){
			back.visible = false;
			face.visible = true;
			if (icon == null){
				icon = new ItemSprite( shownItem() );
				icon.origin.set( icon.width / 2f, icon.height / 2f );
				icon.scale.set( k );
				add( icon );
				layout();
			}
			flipFx( this );
			if (sound){
				if (res.stars >= 5)      bigReveal();
				else if (res.stars == 4) Sample.INSTANCE.play( Assets.Sounds.CHARMS, 0.9f, 1.15f );
				else                     Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.6f, 1.25f );
			}
		}

		void revealNow( boolean sound ){
			if (!face.visible) showFace( sound );
			shimmer = -1;
			t = 1;
			finishFlip();
		}

		private void finishFlip(){
			face.scale.set( k );
			if (icon != null) icon.scale.set( k );
			back.brightness( 1f );
			back.resetColor();
			for (Image s : stars) s.visible = true;
			revealed = true;
		}

		@Override
		public void update() {
			super.update();
			float e = Game.elapsed;

			if (shimmer >= 0){
				//금빛으로 떨림
				shimmer -= e;
				float w = (float) Math.sin( time * 40f );
				back.brightness( 1.3f + 0.4f * w );
				int sc = shimmerColor( res.stars );
				float st = 0.25f + 0.15f * w;
				back.ra = ((sc >> 16) & 0xFF) / 255f * st;
				back.ga = ((sc >> 8) & 0xFF) / 255f * st;
				back.ba = (sc & 0xFF) / 255f * st;
				back.x = cx - back.width / 2f + w * 0.6f * k;
				glow.alpha( Math.min( 0.8f, glow.alpha() + e * 2f ) );
				if (shimmer < 0){
					back.x = cx - back.width / 2f;
					t = 0;
				}
			} else if (t >= 0 && !revealed){
				t += e / FLIP_TIME;
				if (t < 0.5f){
					back.scale.x = k * Math.max( 0.01f, 1f - t * 2f );
				} else {
					if (!face.visible) showFace( true );
					float s = Math.min( 1f, (t - 0.5f) * 2f );
					face.scale.x = k * Math.max( 0.01f, s );
					if (icon != null) icon.scale.x = k * Math.max( 0.01f, s );
				}
				if (t >= 1f) finishFlip();
			}

			if (revealed){
				age += e;
				if (res.stars >= 4){
					glow.alpha( 0.35f + 0.2f * (float) Math.sin( age * 3f ) );
				} else {
					glow.alpha( 0 );
				}
			}
		}
	}
}
