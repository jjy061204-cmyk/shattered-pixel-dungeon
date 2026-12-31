/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검술 (12-25): 공격 자세와 방어 자세, 기세, 집중(드워프 수도승처럼 공격 하나를 튕김)과 갈래마다의 고유 효과
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.AuraBlade;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.StanceUnity;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.effects.SaintFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Swift;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.AttackIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSwordArts;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Image;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class Swordsmanship extends Buff implements ActionIndicator.Action {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final int MAX_MOMENTUM = 6;
	public static final float ATTACK_BONUS = 0.1f, GUARD_WEAK = 0.25f, GUARD_WEAK_ROYAL = 0.1f, GUARD_BLOCK = 0.15f;
	public static final float HEAVY_POWER = 0.3f, HEAVY_SLOW = 1.25f;   //변경 중검술: 무겁고 느린 검
	//검성: 자세의 구분이 없음. 튕겨 내면 바로 되받아치고 다음 공격이 강해짐
	public static final float SAINT_RIPOSTE = 0.8f, SAINT_EDGE = 0.3f;
	public static final int VEIL = 2, VEIL_TURNS = 5;
	public static final float FLURRY = 0.07f, IAI = 0.2f, RIPOSTE_SOUTH = 0.5f, RIPOSTE_ROYAL = 0.6f;
	private static final int FLURRY_CAP = 5, IAI_CAP = 4, GRUDGE_CAP = 4;

	private boolean guard = false;
	private int momentum = 0;
	private float calm = 0;            //적이 보이지 않은 턴
	private boolean focus = false;     //다음 공격 하나를 튕길 준비
	private float focusIn = 0;
	private int quickWait = 0, quickOut = 0;  //빠른 전환을 다시 쓸 때까지 (방어 자세로 · 공격 자세로)
	private boolean sworn = false;     //방패의 서약으로 얻은 집중 (튕겨 내도 기세가 오르지 않음 — 서약만 되풀이해 끝없이 막지 못하게, 12-31)
	private int tally = 0;             //집중 유지: 공격 자세에서 맞힌 횟수
	private int flurry = 0, flurryLeft = 0;   //남부: 이어서 맞힌 횟수
	private int iai = 0;               //동방: 거합
	private boolean struck = false;    //이번 턴에 공격했는지
	private int grudge = 0;            //왕실: 튕겨 낸 횟수
	private boolean riposteReady = false, stung = false;     //응수 (튕겨 낸 뒤 · 공격 자세에서 맞은 뒤)
	public boolean art = false;        //검술 기술로 때리는 중 (기세가 오르지 않음)
	private boolean countering = false;
	private int beat = 0, beatLeft = 0;       //서부: 다음에 휘두를 손 (0 오른손 · 1 왼손 · 2 쌍격)
	private boolean pair = false;      //쌍격의 왼손을 휘두르는 중
	private boolean edge = false;      //검성: 튕겨 낸 뒤의 강한 한 번
	private int veil = 0, veilLeft = 0;       //검성: 검막 (남은 횟수와 턴)
	private SwordArt lastArt = null;   //검성: 길게 누르면 다시 쓰는 기술
	private SaintFX.Halo halo = null;
	private Char attacker = null;     //방금 공격해 온 적 (defenseSkill → defenseVerb)

	public static Swordsmanship of( Hero hero ){
		return hero == null ? null : hero.buff( Swordsmanship.class );
	}

	private Hero hero(){ return (Hero) target; }
	public SwordStyle style(){ return SwordStyle.of( hero() ); }
	public boolean saint(){ return style() == SwordStyle.SAINT; }
	//방어 자세의 이점을 누리는지 · 공격 자세의 이점을 누리는지 (검성은 늘 둘 다)
	public boolean guarding(){ return guard || saint(); }
	public boolean attacking(){ return !guard || saint(); }
	public int veil(){ return veil; }
	public void setLastArt( SwordArt a ){ lastArt = a; }
	public int momentum(){ return momentum; }
	public boolean focused(){ return focus || (target != null && target.buff( Bulwark.class ) != null); }
	public int focusLeft(){ return (int) Math.ceil( focusIn ); }
	public int flurry(){ return flurry; }
	public int flurryCap(){ return FLURRY_CAP + KnightTalents.flurryBonus( hero() ); }
	public int peekIai(){ return iai; }
	public int iaiCap(){ return IAI_CAP + KnightTalents.iaiBonus( hero() ); }
	public int grudge(){ return grudge; }

	private int focusTurns(){
		int n = Math.max( 2, style().focusTurns - KnightTalents.focusHaste( hero() ) );
		return StanceUnity.of( hero() ) != null ? Math.max( 1, n / 2 ) : n;   //공방일체: 두 배로 빨리
	}

	@Override
	public boolean attachTo( Char target ){
		if (!super.attachTo( target )) return false;
		syncHand();
		ActionIndicator.setAction( this );
		return true;
	}

	@Override
	public void detach(){
		super.detach();
		ActionIndicator.clearAction( this );
	}

	private void refresh(){
		ActionIndicator.refresh();
		BuffIndicator.refreshHero();
		com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.refresh();
	}

	@Override
	public boolean act(){
		Hero h = hero();
		SwordStyle st = style();
		if (quickWait > 0) quickWait--;
		if (quickOut > 0) quickOut--;
		//적이 보이지 않으면 기세가 천천히 가라앉음
		if (h.visibleEnemies() == 0){
			calm++;
			if (calm >= 5 && momentum > 0){
				calm = 2;
				momentum--;
			}
		} else calm = 0;
		if (st == SwordStyle.SAINT) guard = false;
		if (veil > 0 && (--veilLeft <= 0 || st != SwordStyle.SAINT)) veil = 0;
		//방어 자세: 집중이 차오름
		if (guarding() && !focus && !walled()){
			focusIn--;
			if (focusIn <= 0) fillFocus();
		}
		//남부: 세 턴 동안 맞히지 못하면 연격이 끊김
		if (flurry > 0 && --flurryLeft <= 0) flurry = 0;
		//서부: 세 턴 동안 휘두르지 않으면 다시 오른손부터
		if (beat > 0 && (--beatLeft <= 0 || !twin())) setBeat( 0 );
		//동방: 검을 휘두르지 않은 턴마다 거합이 쌓임
		if (st == SwordStyle.EAST && !struck && iai < iaiCap()) iai++;
		struck = false;
		halo();
		refresh();
		spend( TICK );
		return true;
	}

	//검성: 기세만큼의 빛의 검이 등 뒤에 떠 있음
	private void halo(){
		//층에 막 들어선 때에는 그림이 아직 화면에 얹히기 전이므로, 얹혔는지는 묻지 않음
		if (!saint() || target.sprite == null){
			if (halo != null) halo.end();
			halo = null;
			return;
		}
		if (halo == null || halo.parent == null) halo = SaintFX.Halo.rise( hero(), this );
	}

	@Override
	public void fx( boolean on ){
		if (on) halo();
		else if (halo != null){
			halo.end();
			halo = null;
		}
	}

	//검막: 물리 공격을 이만큼 튕겨 냄
	public void raiseVeil( int n ){
		veil = n;
		veilLeft = VEIL_TURNS + 1;
		halo();
		refresh();
	}

	// ── 자세 (턴을 쓰지 않음)
	public void swap(){
		if (saint()) return;
		guard = !guard;
		focus = false;
		focusIn = focusTurns();
		if (guard && KnightTalents.quickStance( hero() ) > 0 && quickWait <= 0){
			quickWait = KnightTalents.quickStance( hero() );
			fillFocus();
		}
		if (!guard && KnightTalents.quickStance( hero() ) > 0 && quickOut <= 0 && momentum < MAX_MOMENTUM && !walled()){
			quickOut = KnightTalents.quickStance( hero() );
			gainMomentum( KnightTalents.QUICK_MOMENTUM );
		}
		StanceUnity.onSwap( hero(), this );
		Sample.INSTANCE.play( guard ? Assets.Sounds.HIT_PARRY : Assets.Sounds.MISS, 0.7f, guard ? 0.8f : 1.2f );
		if (target.sprite != null) target.sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, guard ? "to_guard" : "to_attack" ) );
		refresh();
	}

	public void fillFocus(){
		focus = true;
		sworn = false;
		focusIn = 0;
		refresh();
	}

	//방패의 서약: 이미 스스로 집중했으면 그대로 둠
	public void swearFocus(){
		if (focus) return;
		fillFocus();
		sworn = true;
	}

	//집중까지 남은 턴을 줄임
	private void quicken( int n ){
		if (n <= 0 || focus || !guarding() || walled()) return;
		focusIn -= n;
		if (focusIn <= 0) fillFocus();
	}

	//철벽을 펼친 동안에는 기세를 얻거나 집중할 수 없음 (철벽을 끊임없이 이어 쓰지 못하게, 12-31)
	private boolean walled(){ return target != null && target.buff( Bulwark.class ) != null; }

	//튕겨 낸 횟수를 하나 더함 (공격 자세의 방패의 서약)
	public void addGrudge(){
		grudge = Math.min( GRUDGE_CAP, grudge + 1 );
		refresh();
	}

	// ── 기세
	public void gainMomentum( int n ){
		if (walled()) return;
		momentum = Math.min( MAX_MOMENTUM, momentum + n );
		calm = 0;
		refresh();
	}

	public void spendMomentum( int n ){
		momentum = Math.max( 0, momentum - n );
		refresh();
	}

	public int takeGrudge(){
		int g = grudge;
		grudge = 0;
		return g;
	}

	public void setIai( int n ){ iai = Math.max( 0, Math.min( iaiCap(), n ) ); }

	//일섬을 마친 뒤: 거합을 비우되, 처치했으면 잔심만큼 남김
	public void settleIai( Hero hero ){
		iai = Math.min( iaiCap(), lingering );
		lingering = 0;
		refresh();
	}
	private int lingering = 0;

	// ── 서부 쌍검술: 오른손 → 왼손 → 쌍격(양손으로 한 번씩)을 되풀이
	//양손에 근접 무기를 들고 있는지
	public boolean twin(){
		Hero h = hero();
		return h != null && style() == SwordStyle.TWIN && h.belongings.weapon() instanceof MeleeWeapon && h.belongings.secondWep() instanceof MeleeWeapon;
	}

	public int beat(){ return beat; }

	public void setBeat( int n ){
		if (n != 2 && AuraBlade.active( target ) && twin()) n = 2;   //오러 블레이드: 늘 쌍격
		boolean moved = beat != n;
		beat = n;
		beatLeft = 4;
		syncHand();
		if (moved && Dungeon.hero == target){
			refresh();
			if (target.sprite != null) AttackIndicator.updateState();   //손마다 닿는 거리가 다를 수 있음
		}
	}

	//지금 휘두를 손을 가방에 알림 (Belongings.attackingWeapon)
	public void syncHand(){
		if (target instanceof Hero && ((Hero) target).belongings != null) ((Hero) target).belongings.offhand = beat == 1;
	}

	//두 손의 무기를 바꿔 듦 (턴을 쓰지 않음)
	public boolean swapHands(){
		if (!twin()) return false;
		Hero h = hero();
		KindOfWeapon w = h.belongings.weapon;
		h.belongings.weapon = h.belongings.secondWep;
		h.belongings.secondWep = w;
		if (h.sprite != null) h.sprite.operate( h.pos );
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK );
		Item.updateQuickslot();
		AttackIndicator.updateState();
		refresh();
		return true;
	}

	//이어서 한 번 더 휘두를 수 있는지: 첫 타에 동료가 되었거나(타락) 매혹되었거나 닿지 않게 되면 멈춤
	public static boolean canStrike( Hero hero, Char enemy ){
		return enemy != null && enemy.isAlive() && hero.isAlive() && enemy.alignment != Char.Alignment.ALLY && !hero.isCharmedBy( enemy ) && hero.canAttack( enemy );
	}

	//평타 한 번을 마친 뒤 (Hero.onAttackComplete): 쌍격이면 왼손도 이어서 휘두름. 더 걸리는 시간을 돌려줌 (두 무기 중 느린 쪽에 맞춤)
	public static float afterAttack( Hero hero, Char enemy, float delay ){
		Swordsmanship s = of( hero );
		if (s == null || s.style() != SwordStyle.TWIN) return 0f;
		if (!s.twin()){
			s.setBeat( 0 );
			return 0f;
		}
		float more = 0f;
		if (s.beat == 2){
			KindOfWeapon right = hero.belongings.weapon(), left = hero.belongings.secondWep();
			float r = right.delayFactor( hero ), l = left.delayFactor( hero );
			boolean rush = hero.buff( Swift.Rush.class ) != null;
			hero.belongings.offhand = true;
			//오른손에 맞아 밀려나거나 타락한 적, 왼손의 무기가 닿지 않는 적은 치지 않음 (이때는 오른손만큼의 시간만 듦)
			if (canStrike( hero, enemy )){
				if (l > r && r > 0) more = delay * (l / r - 1f);
				s.pair = true;
				hero.attack( enemy );
				s.pair = false;
				//왼손에서 찰나가 발동: 시간은 이미 정해졌으므로 여기서 줄임
				if (!rush && hero.buff( Swift.Rush.class ) != null) more -= (delay + more) * (1f - 1f / Swift.FASTER);
			}
		}
		s.setBeat( (s.beat + 1) % 3 );
		return more;
	}

	// ── 공격 (Hero.damageRoll · Hero.attackProc · Hero.attackDelay)
	public static float damageMult( Hero hero ){
		Swordsmanship s = of( hero );
		if (s == null || hero.belongings.attackingWeapon() instanceof MissileWeapon) return 1f;
		SwordStyle st = s.style();
		float m = !s.attacking() ? 1f - (st == SwordStyle.ROYAL ? GUARD_WEAK_ROYAL : GUARD_WEAK) : 1f + ATTACK_BONUS + KnightTalents.firmStance( hero );
		if (s.countering) m = 1f;
		if (st == SwordStyle.EAST) m *= 1f + IAI * s.iai;
		if (st == SwordStyle.HEAVY) m *= 1f + HEAVY_POWER;
		m *= 1f + Math.max( s.riposteReady ? KnightTalents.riposte( hero ) : 0, s.stung && !s.countering ? KnightTalents.payback( hero ) : 0 );
		Bulwark wall = s.countering ? null : hero.buff( Bulwark.class );
		if (wall != null) m *= 1f + wall.power;
		if (s.edge && !s.countering) m *= 1f + SAINT_EDGE;
		m *= StanceUnity.damageMult( hero, s.guard );
		return m;
	}

	public static float attackSpeed( Hero hero ){
		Swordsmanship s = of( hero );
		if (s == null) return 1f;
		return s.style() == SwordStyle.SOUTH ? 1f + FLURRY * s.flurry : s.style() == SwordStyle.HEAVY && !(hero.belongings.attackingWeapon() instanceof MissileWeapon) ? 1f / HEAVY_SLOW : 1f;
	}

	//맞힌 근접 공격의 피해 (방어력까지 셈한 뒤): 무너진 적에게 더, 넓은 칼날, 오러 블레이드
	public static int onStrike( Hero hero, Char enemy, int damage ){
		Swordsmanship s = of( hero );
		if (s == null || enemy == null || damage <= 0 || hero.belongings.attackingWeapon() instanceof MissileWeapon) return damage;
		boolean basic = !s.art && !s.countering;
		damage = Math.round( damage * KnightTalents.crushing( hero, enemy ) );
		float wide = basic && s.style() == SwordStyle.HEAVY ? KnightTalents.wideBlade( hero ) : 0;
		if (wide > 0) for (int c : Lifeline.slashSides( hero.pos, enemy.pos, Dungeon.level.width(), Dungeon.level.length() )){
			Char o = Actor.findChar( c );
			if (o != null && o != enemy && o != hero && Char.foeTarget( o )) o.damage( Math.max( 1, Math.round( damage * wide ) ), hero );
		}
		return AuraBlade.onStrike( hero, enemy, damage, basic, s.pair );
	}

	public static void onHeroHit( Hero hero, Char enemy ){
		Swordsmanship s = of( hero );
		if (s == null || enemy == null || hero.belongings.attackingWeapon() instanceof MissileWeapon) return;
		s.struck = true;
		s.riposteReady = false;
		if (!s.countering) s.stung = false;
		s.show( enemy, true );
		if (!s.art && !s.countering){
			s.quicken( KnightTalents.openingGuard( hero, enemy ) );
			int keen = KnightTalents.keenHits( hero );
			if (keen > 0 && ++s.tally >= keen){
				s.tally = 0;
				s.gainMomentum( 1 );
			}
			if (s.style() == SwordStyle.ROYAL) OathShield.gain( hero, KnightTalents.kingsShield( hero, true ) );
		}
		if (!s.art && !s.countering) s.gainMomentum( 1 + KnightTalents.openingBlow( hero, enemy ) + (StanceUnity.of( hero ) != null && s.attacking() ? 1 : 0) );
		if (!s.countering) s.edge = false;
		//검성: 평타를 맞힐 때마다 튕겨 낼 준비가 한 턴씩 빨라짐
		if (s.saint() && !s.art && !s.countering && !s.focus && --s.focusIn <= 0) s.fillFocus();
		StanceUnity.onHit( hero );
		if (s.style() == SwordStyle.HEAVY) Posture.shake( hero, enemy, 1 );
		if (s.style() == SwordStyle.SOUTH){
			s.flurry = Math.min( s.flurryCap(), s.flurry + 1 );
			s.flurryLeft = 4;
		}
		if (s.style() == SwordStyle.EAST) s.iai = 0;
		s.refresh();
	}

	//빗나가도 검을 휘두른 것으로 침
	public static void onHeroSwing( Hero hero, Char enemy ){
		Swordsmanship s = of( hero );
		if (s == null) return;
		s.struck = true;
		if (!(hero.belongings.attackingWeapon() instanceof MissileWeapon)) s.show( enemy, false );
	}

	//평타마다 유파에 맞게 검을 휘두르는 모습. 세 턴 안에 이어 때리면 다음 동작으로 (기술과 반격은 저마다 따로 그림)
	private int step = -1;
	private float lastSwing = -100;

	@Override
	public void fixTime( float decrement ) {
		super.fixTime( decrement );
		lastSwing -= decrement;   //저장할 때 시계가 당겨지면 함께
	}

	private void show( Char enemy, boolean hit ){
		if (art || countering || pair || enemy == null) return;
		step = Actor.now() - lastSwing <= 3f ? step + 1 : 0;
		lastSwing = Actor.now();
		SwordStyle st = style();
		if (st == SwordStyle.TWIN) SwordStyleFX.twin( hero(), enemy.sprite, twin() ? beat : 0, hit );
		else if (st == SwordStyle.SAINT) SaintFX.attack( hero(), enemy.sprite, step, edge, hit );
		else SwordStyleFX.attack( hero(), enemy.sprite, st, step, st == SwordStyle.EAST ? iai : flurry, hit );
		if (AuraBlade.active( target )) SwordStyleFX.aura( hero(), enemy.sprite, st, step, hit );
	}

	public static void onKill( Hero hero ){
		KnightTalents.onKill( hero );
		AuraBlade.onKill( hero );
		Swordsmanship s = of( hero );
		if (s != null && s.style() == SwordStyle.EAST) {
			int back = KnightTalents.lingering( hero );
			s.lingering = back;
			s.setIai( Math.max( s.iai, back ) );
			s.refresh();
		}
	}

	// ── 방어 (Hero.defenseSkill · Hero.defenseVerb · Hero.damage)
	public static boolean parries( Hero hero ){
		Swordsmanship s = of( hero );
		return s != null && hero.paralysed == 0 && (s.guarding() && s.focus || s.saint() && s.veil > 0 || hero.buff( Bulwark.class ) != null);
	}

	public static float evasionMult( Hero hero ){
		Swordsmanship s = of( hero );
		return s != null && s.style() == SwordStyle.EAST && s.iai >= s.iaiCap() ? 1f + KnightTalents.stillBlade( hero ) : 1f;
	}

	public static void incoming( Hero hero, Char enemy ){
		Swordsmanship s = of( hero );
		if (s != null) s.attacker = enemy;
	}

	public static void parried( Hero hero ){
		Swordsmanship s = of( hero );
		s.parried( s.attacker );
		s.attacker = null;
	}

	//튕겨 냄: 집중을 쓰고 기세 +2, 갈래마다 반격
	private void parried( final Char enemy ){
		final Hero h = hero();
		boolean wall = h.buff( Bulwark.class ) != null;
		//검막은 집중을 다 쓴 뒤에 하나씩 줄어들고, 이때는 기세를 얻지 않음
		boolean curtain = !wall && !focus && saint() && veil > 0;
		boolean oath = !wall && !curtain && sworn;
		if (curtain) veil--;
		else if (!wall){
			focus = sworn = false;
			focusIn = focusTurns();
		}
		if (!curtain && !oath) gainMomentum( 2 );   //철벽 동안에는 gainMomentum이 막음
		if (saint()){
			edge = true;
			//빠른 전환: 검성은 자세를 바꾸지 않으므로, 튕겨 내는 즉시 다시 준비함
			if (!curtain && !wall && KnightTalents.quickStance( h ) > 0 && quickWait <= 0){
				quickWait = KnightTalents.quickStance( h );
				fillFocus();
			}
			SaintFX.parry( h, enemy );
		}
		if (guarding() && KnightTalents.riposte( h ) > 0) riposteReady = true;
		SwordStyle st = style();
		if (st == SwordStyle.EAST) setIai( iai + 2 );
		if (st == SwordStyle.HEAVY) Posture.shake( h, enemy, 2 );
		StanceUnity.onParry( h );
		if (st == SwordStyle.TWIN && twin()) setBeat( 2 );
		if (st == SwordStyle.ROYAL){
			grudge = Math.min( GRUDGE_CAP, grudge + 1 );
			OathShield.gain( h, KnightTalents.kingsShield( h, false ) );
		}
		final float back = st == SwordStyle.SOUTH ? RIPOSTE_SOUTH : st == SwordStyle.ROYAL ? RIPOSTE_ROYAL + KnightTalents.ironOath( h )
				: st == SwordStyle.SAINT ? SAINT_RIPOSTE + KnightTalents.saintRiposte( h ) : 0;
		//검성의 되받아치기는 빛의 검이 날아가므로 보이는 적이면 거리를 가리지 않음
		if (back > 0 && enemy != null && (Dungeon.level.adjacent( h.pos, enemy.pos ) || st == SwordStyle.SAINT && Dungeon.level.heroFOV[enemy.pos])){
			//적의 공격이 끝난 다음 순간에 되받아침
			Actor.add( new Actor() {
				{ actPriority = VFX_PRIO; }
				@Override
				protected boolean act(){
					Actor.remove( this );
					if (enemy.isAlive() && h.isAlive() && Char.foeTarget( enemy )){
						if (saint()) SaintFX.riposte( h, enemy.sprite );
						else SwordStyleFX.riposte( h, enemy.sprite, style() );
						countering = true;
						h.attack( enemy, back, 0, Char.INFINITE_ACCURACY );
						countering = false;
					}
					return true;
				}
			} );
		}
		refresh();
	}

	public static int reduceDamage( Hero hero, int dmg, Object src ){
		Swordsmanship s = of( hero );
		if (s != null && dmg > 0 && s.attacking() && src instanceof Char && src != hero && KnightTalents.payback( hero ) > 0) s.stung = true;
		if (s == null || !s.guarding() || dmg <= 0 || src instanceof Hunger) return dmg;
		return Math.max( 1, Math.round( dmg * (1f - GUARD_BLOCK - KnightTalents.firmStance( hero )) * StanceUnity.damageTaken( hero ) ) );
	}

	//철벽: 받는 물리 공격을 모두 튕김
	public static class Bulwark extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		@Override public int icon(){ return BuffIndicator.PARRY; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1.2f, 1f, 0.4f ); }
		public float power = 0;   //공격 자세에서 펼쳤을 때의 근접 피해 증가 (철벽의 서약)
		@Override public String desc(){ return Messages.get( this, "desc", dispTurns() ) + (power > 0 ? "\n\n" + Messages.get( this, "power", Math.round( 100 * power ) ) : ""); }
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "power", power ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); power = b.getFloat( "power" ); }
	}

	// ── 보이는 것
	@Override public int icon(){ return guarding() ? BuffIndicator.PARRY : BuffIndicator.WEAPON; }

	//방어 자세에서 집중이 차면 금빛
	@Override public void tintIcon( Image icon ){
		if (!guarding()) icon.hardlight( 1f, 0.55f, 0.45f );
		else if (focus) icon.hardlight( 1.4f, 1.15f, 0.4f );
		else if (saint()) icon.hardlight( 0.75f, 0.95f, 1.2f );
		else icon.hardlight( 0.5f, 0.7f, 1.1f );
	}

	@Override public float iconFadePercent(){ return guarding() && !focus ? Math.max( 0, Math.min( 1f, focusIn / focusTurns() ) ) : 0; }

	@Override public String iconTextDisplay(){ return Integer.toString( momentum ); }

	@Override public String name(){ return style().title(); }

	@Override
	public String desc(){
		SwordStyle st = style();
		if (st == SwordStyle.SAINT){
			String t = Messages.get( this, "saint_desc", Math.round( 100 * (ATTACK_BONUS + KnightTalents.firmStance( hero() )) ), Math.round( 100 * (GUARD_BLOCK + KnightTalents.firmStance( hero() )) ), focusTurns(),
					Math.round( 100 * (SAINT_RIPOSTE + KnightTalents.saintRiposte( hero() )) ), Math.round( 100 * SAINT_EDGE ) );
			t += "\n\n" + Messages.get( this, "momentum", momentum, MAX_MOMENTUM );
			t += "\n" + (focus ? Messages.get( this, "focus_ready" ) : Messages.get( this, "focus_in", focusLeft() ));
			if (veil > 0) t += "\n" + Messages.get( this, "veil", veil, Math.max( 1, veilLeft ) );
			if (edge) t += "\n" + Messages.get( this, "edge" );
			return t;
		}
		String d = Messages.get( this, guard ? "guard_desc" : "attack_desc", Math.round( 100 * (ATTACK_BONUS + KnightTalents.firmStance( hero() )) ),
				Math.round( 100 * (st == SwordStyle.ROYAL ? GUARD_WEAK_ROYAL : GUARD_WEAK) ), Math.round( 100 * (GUARD_BLOCK + KnightTalents.firmStance( hero() )) ), focusTurns() );
		d += "\n\n" + (guard ? st.guardDesc() : st.attackDesc());
		d += "\n\n" + Messages.get( this, "momentum", momentum, MAX_MOMENTUM );
		if (guard) d += "\n" + (focus ? Messages.get( this, sworn ? "focus_sworn" : "focus_ready" ) : Messages.get( this, "focus_in", focusLeft() ));
		if (st == SwordStyle.SOUTH) d += "\n" + Messages.get( this, "flurry", flurry, flurryCap() );
		if (st == SwordStyle.EAST)  d += "\n" + Messages.get( this, "iai", iai, iaiCap() );
		if (st == SwordStyle.ROYAL) d += "\n" + Messages.get( this, "grudge", grudge, GRUDGE_CAP );
		if (st == SwordStyle.TWIN)  d += "\n" + Messages.get( this, twin() ? "beat_" + beat : "one_hand" );
		return d;
	}

	// ── 행동 버튼: 누르면 검술 창, 길게 누르면 자세 바꾸기
	@Override public String actionName(){ return style().title(); }
	@Override public int actionIcon(){ return saint() ? HeroIcon.SWORD_SAINT : guard ? HeroIcon.STANCE_GUARD : HeroIcon.STANCE_ATTACK; }

	@Override
	public Visual secondaryVisual(){
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( Integer.toString( momentum ) );
		txt.hardlight( focus ? 0xFFE060 : beat == 2 && twin() ? SwordStyle.TWIN.color : 0xFFFFFF );   //서부는 쌍격이 준비되면 푸르게
		txt.measure();
		return txt;
	}

	@Override public int indicatorColor(){ return saint() ? 0x3A5A8C : guard ? 0x2C4470 : 0x7A2C22; }
	@Override public void doAction(){ GameScene.show( new WndSwordArts( this, hero() ) ); }
	@Override
	public boolean doLongAction(){
		if (!saint()) swap();
		//검성은 바꿀 자세가 없으므로 방금 쓴 기술을 다시 씀
		else if (lastArt != null && lastArt.style == SwordStyle.SAINT && lastArt.canUse( hero() )) lastArt.use( hero() );
		else doAction();
		return true;
	}

	@Override
	public void storeInBundle( Bundle b ){
		super.storeInBundle( b );
		b.put( "guard", guard ); b.put( "momentum", momentum ); b.put( "focus", focus ); b.put( "focus_in", focusIn ); b.put( "quick", quickWait ); b.put( "quick_out", quickOut ); b.put( "sworn", sworn ); b.put( "tally", tally ); b.put( "stung", stung );
		b.put( "flurry", flurry ); b.put( "flurry_left", flurryLeft ); b.put( "iai", iai ); b.put( "grudge", grudge ); b.put( "riposte", riposteReady );
		b.put( "beat", beat ); b.put( "beat_left", beatLeft ); b.put( "edge", edge ); b.put( "veil", veil ); b.put( "veil_left", veilLeft );
	}

	@Override
	public void restoreFromBundle( Bundle b ){
		super.restoreFromBundle( b );
		guard = b.getBoolean( "guard" ); momentum = b.getInt( "momentum" ); focus = b.getBoolean( "focus" ); focusIn = b.getFloat( "focus_in" ); quickWait = b.getInt( "quick" );
		quickOut = b.getInt( "quick_out" ); sworn = b.getBoolean( "sworn" ); tally = b.getInt( "tally" ); stung = b.getBoolean( "stung" );
		flurry = b.getInt( "flurry" ); flurryLeft = b.getInt( "flurry_left" ); iai = b.getInt( "iai" ); grudge = b.getInt( "grudge" ); riposteReady = b.getBoolean( "riposte" );
		beat = b.getInt( "beat" ); beatLeft = b.getInt( "beat_left" ); edge = b.getBoolean( "edge" ); veil = b.getInt( "veil" ); veilLeft = b.getInt( "veil_left" );
	}
}
