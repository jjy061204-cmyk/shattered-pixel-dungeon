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

package com.shatteredpixel.shatteredpixeldungeon.items.weapon;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bullseye;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Blooming;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArcaneBowFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.BowFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.utils.Bundle;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RevealedArea;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.huntress.NaturesPower;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.RingOfSharpshooting;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Blindweed;
import com.shatteredpixel.shatteredpixeldungeon.plants.Firebloom;
import com.shatteredpixel.shatteredpixeldungeon.plants.Icecap;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.shatteredpixel.shatteredpixeldungeon.plants.Sorrowmoss;
import com.shatteredpixel.shatteredpixeldungeon.plants.Stormvine;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;
import java.util.HashSet;

public class SpiritBow extends Weapon {
	
	public static final String AC_SHOOT		= "SHOOT";
	
	{
		image = ItemSpriteSheet.SPIRIT_BOW;
		
		defaultAction = AC_SHOOT;
		usesTargeting = true;
		
		unique = true;
		bones = false;
	}
	
	public static final String AC_TRANSFORM = "TRANSFORM";
	public static final String AC_EVOLVE    = "EVOLVE";

	//모드: 사냥꾼이 전직하면 활에 새 힘이 깃들고, 원하면 '변형'할 수 있음 (12-25, 사용자 결정: 할지 말지 고름, 되돌릴 수 없음)
	// 저격의 활: 레벨마다 1%의 치명타(2배) / 생명의 활: 드물게 속박 또는 생장, 풀 위에서 +20% 공격 속도 / 표적의 활: 표적지 표식, 힘의 10% 추가 피해
	//변형하지 않은 채 30레벨이 되면 '영혼의 마법궁'으로 진화할 수 있음: 5레벨만큼 센 피해와 강화 +1(30레벨에 +7), 힘의 15% 추가 피해, 치명타 20%, 적 관통
	public enum Form {
		SPIRIT, SNIPER, WARDEN, THROWER, ARCANE;
		public String key(){ return name().toLowerCase( java.util.Locale.ENGLISH ); }
		public int image(){
			switch (this){
				case SPIRIT: return ItemSpriteSheet.SPIRIT_BOW;
				case ARCANE: return ItemSpriteSheet.ARCANE_BOW;
				default:     return ItemSpriteSheet.SUBCLASS_BOW + ordinal() - 1;
			}
		}
	}

	public static final float CRIT_PER_LEVEL = 0.01f;
	public static final float LIFE_CHANCE = 0.1f;          //속박 10%, 생장 10%
	public static final float GRASS_SPEED = 0.2f;
	public static final float STR_BONUS = 0.1f;
	public static final int   EVOLVE_LEVEL = 30;
	public static final float ARCANE_CRIT = 0.2f;
	public static final float ARCANE_STR = 0.15f;
	public static final int   ARCANE_LEVELS = 5;           //피해와 강화 수치를 셀 때 더하는 레벨

	private Form form = Form.SPIRIT;
	private boolean powerHinted = false, evolveHinted = false;

	public Form form(){
		return form;
	}

	//개발자 상자에서 바로 꺼내는 활 (변형·진화를 마친 모습도)
	public static SpiritBow of( Form f ){
		SpiritBow b = new SpiritBow();
		b.form = f;
		return b;
	}

	public static Form ofSubclass( Hero h ){
		if (h == null || h.subClass == null) return Form.SPIRIT;
		switch (h.subClass){
			case SNIPER:  return Form.SNIPER;
			case WARDEN:  return Form.WARDEN;
			case THROWER: return Form.THROWER;
			default:      return Form.SPIRIT;
		}
	}

	public boolean canTransform( Hero h ){
		return form == Form.SPIRIT && ofSubclass( h ) != Form.SPIRIT;
	}

	public boolean canEvolve( Hero h ){
		return form == Form.SPIRIT && h != null && h.lvl >= EVOLVE_LEVEL;
	}

	//변형·진화할 수 있게 된 순간 한 번씩만 알림 (전직·레벨 업·이어하기 때 불림)
	public static void hint( Hero hero ){
		if (hero == null || !hero.isAlive()) return;
		SpiritBow b = hero.belongings.getItem( SpiritBow.class );
		if (b == null) return;
		boolean told = false;
		if (!b.powerHinted && b.canTransform( hero )){
			b.powerHinted = told = true;
			GLog.p( Messages.get( SpiritBow.class, "power_hint" ) );
		}
		if (!b.evolveHinted && b.canEvolve( hero )){
			b.evolveHinted = told = true;
			GLog.p( Messages.get( SpiritBow.class, "evolve_hint" ) );
		}
		if (told && hero.sprite != null && hero.sprite.parent != null) ArcaneBowFX.motes( hero.sprite, 12 );
	}

	private void confirm( final Hero hero, final Form to ){
		GameScene.show( new WndOptions( new ItemSprite( to.image(), null ),
				Messages.titleCase( formName( to ) ),
				Messages.get( SpiritBow.class, to == Form.ARCANE ? "evolve_ask" : "transform_ask", effectDesc( to ) ),
				Messages.get( SpiritBow.class, to == Form.ARCANE ? "evolve_yes" : "transform_yes" ),
				Messages.get( SpiritBow.class, "transform_no" ) ){
			@Override
			protected void onSelect( int index ) {
				if (index == 0 && hero.isAlive() && hero.belongings.contains( SpiritBow.this )
						&& (to == Form.ARCANE ? canEvolve( hero ) : canTransform( hero ))) become( hero, to );
			}
		} );
	}

	public void become( Hero hero, Form to ){
		form = to;
		updateQuickslot();
		GLog.p( Messages.get( SpiritBow.class, to == Form.ARCANE ? "evolved" : "changed", formName( to ) ) );
		hero.sprite.operate( hero.pos );
		if (to == Form.ARCANE){
			Sample.INSTANCE.play( Assets.Sounds.MASTERY );
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.1f );
			new Flare( 8, 40 ).color( 0x58C8FF, true ).show( hero.sprite, 2.2f );
			ArcaneBowFX.motes( hero.sprite, 30 );
			ArcaneBowFX.ascend( hero.sprite.center() );
		} else {
			Sample.INSTANCE.play( Assets.Sounds.EVOKE );
			BowFX.preload( to );
			if (to == Form.WARDEN) hero.sprite.emitter().burst( LeafParticle.GENERAL, 16 );
			else ArcaneBowFX.motes( hero.sprite, 16 );
		}
		hero.spendAndNext( Actor.TICK );
	}

	public float critChance( Hero hero ){
		return critChance( form, hero );
	}
	private static float critChance( Form f, Hero hero ){
		if (f == Form.SNIPER) return Math.min( 1f, CRIT_PER_LEVEL * hero.lvl );
		return f == Form.ARCANE ? ARCANE_CRIT : 0f;
	}

	public float strBonus( Hero hero ){
		return strBonus( form, hero );
	}
	private static float strBonus( Form f, Hero hero ){
		return hero.STR() * (f == Form.THROWER ? STR_BONUS : f == Form.ARCANE ? ARCANE_STR : 0f);
	}

	private static boolean onGrass( Char ch ){
		int t = Dungeon.level.map[ch.pos];
		return t == Terrain.GRASS || t == Terrain.HIGH_GRASS || t == Terrain.FURROWED_GRASS;
	}

	@Override
	public int image() {
		return form == Form.SPIRIT ? super.image() : form.image();
	}

	public static String formName( Form f ){
		return Messages.get( SpiritBow.class, f == Form.SPIRIT ? "name" : f.key() + "_name" );
	}

	@Override
	public String name() {
		if (form == Form.SPIRIT) return super.name();
		String n = formName( form );
		return enchantment != null && (cursedKnown || !enchantment.curse()) ? enchantment.name( n ) : n;
	}

	@Override
	public String desc() {
		return form == Form.SPIRIT ? super.desc() : Messages.get( SpiritBow.class, form.key() + "_desc" );
	}

	private static String effectDesc( Form f ){
		Hero h = Dungeon.hero;
		switch (f){
			case SNIPER:  return Messages.get( SpiritBow.class, "sniper_effect", Math.round( 100 * critChance( f, h ) ) );
			case WARDEN:  return Messages.get( SpiritBow.class, "warden_effect", Math.round( 100 * LIFE_CHANCE ), Math.round( 100 * GRASS_SPEED ) );
			case THROWER: return Messages.get( SpiritBow.class, "thrower_effect", Math.round( 100 * (1f - Bullseye.EVASION) ), (int) Bullseye.DURATION, Messages.decimalFormat( "#.#", strBonus( f, h ) ) );
			case ARCANE:  return Messages.get( SpiritBow.class, "arcane_effect", Math.round( 100 * ARCANE_CRIT ), Messages.decimalFormat( "#.#", strBonus( f, h ) ) );
			default:      return null;
		}
	}

	private PointF shotFrom, shotTo;      //지금 때리는 마법궁 화살이 나는 줄 (이펙트용)

	//화살이 맞은 순간 활의 힘
	private int formProc( Char attacker, Char defender, int damage ){
		if (!(attacker instanceof Hero)) return damage;
		boolean crit = damage > 0 && Random.Float() < critChance( (Hero) attacker );
		if (crit){
			damage *= 2;
			if (defender.sprite != null) defender.sprite.showStatus( 0xFFD040, Messages.get( SpiritBow.class, "crit" ) );
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.8f, 1.2f );
		}
		if (form != Form.ARCANE && defender.sprite != null && defender.sprite.visible && attacker.sprite != null){
			ArcaneBowFX.formHit( form, attacker.sprite.center(), defender.sprite, crit );
		}
		switch (form){
			case WARDEN:
				float r = Random.Float();
				if (r < LIFE_CHANCE && !defender.flying && !defender.isImmune( Roots.class )){
					Buff.prolong( defender, Roots.class, 3f );
					if (defender.sprite != null) defender.sprite.emitter().burst( LeafParticle.GENERAL, 8 );
				} else if (r < 2 * LIFE_CHANCE){
					Blooming.grow( attacker, defender, 3 );
				}
				break;
			case THROWER:
				Buff.prolong( defender, Bullseye.class, Bullseye.DURATION );
				break;
			case ARCANE:
				if (defender.sprite != null && defender.sprite.visible && attacker.sprite != null){
					PointF body = defender.sprite.center();
					ArcaneBowFX.hit( shotFrom != null ? shotFrom : attacker.sprite.center(), shotTo != null ? shotTo : body, body, crit );
				}
				break;
		}
		return damage;
	}

	private static final String FORM = "form", POWER_HINTED = "power_hinted", EVOLVE_HINTED = "evolve_hinted";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( FORM, form );
		bundle.put( POWER_HINTED, powerHinted );
		bundle.put( EVOLVE_HINTED, evolveHinted );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		form = bundle.contains( FORM ) ? bundle.getEnum( FORM, Form.class ) : Form.SPIRIT;
		powerHinted = bundle.getBoolean( POWER_HINTED );
		evolveHinted = bundle.getBoolean( EVOLVE_HINTED );
	}

	public boolean sniperSpecial = false;
	public float sniperSpecialBonusDamage = 0f;
	
	@Override
	public ArrayList<String> actions(Hero hero) {
		ArrayList<String> actions = super.actions(hero);
		actions.remove(AC_EQUIP);
		actions.add(AC_SHOOT);
		if (canTransform( hero )) actions.add( AC_TRANSFORM );
		if (canEvolve( hero ))    actions.add( AC_EVOLVE );
		return actions;
	}
	
	@Override
	public void execute(Hero hero, String action) {
		
		super.execute(hero, action);
		
		if (action.equals(AC_SHOOT)) {
			
			curUser = hero;
			curItem = this;
			GameScene.selectCell( shooter );
			
		} else if (action.equals( AC_TRANSFORM ) && canTransform( hero )) {
			confirm( hero, ofSubclass( hero ) );
		} else if (action.equals( AC_EVOLVE ) && canEvolve( hero )) {
			confirm( hero, Form.ARCANE );
		}
	}

	private static Class[] harmfulPlants = new Class[]{
			Blindweed.class, Firebloom.class, Icecap.class, Sorrowmoss.class,  Stormvine.class
	};

	@Override
	public int proc(Char attacker, Char defender, int damage) {

		if (attacker.buff(NaturesPower.naturesPowerTracker.class) != null && !sniperSpecial){

			Actor.add(new Actor() {
				{
					actPriority = VFX_PRIO;
				}

				@Override
				protected boolean act() {

					if (Random.Int(12) < ((Hero)attacker).pointsInTalent(Talent.NATURES_WRATH)){
						Plant plant = (Plant) Reflection.newInstance(Random.element(harmfulPlants));
						plant.pos = defender.pos;
						plant.activate( defender.isAlive() ? defender : null );
					}

					if (!defender.isAlive()){
						NaturesPower.naturesPowerTracker tracker = attacker.buff(NaturesPower.naturesPowerTracker.class);
						if (tracker != null){
							tracker.extend(((Hero) attacker).pointsInTalent(Talent.WILD_MOMENTUM));
						}
					}

					Actor.remove(this);
					return true;
				}
			});

		}

		return formProc( attacker, defender, super.proc(attacker, defender, damage) );
	}

	@Override
	public String info() {
		String info = super.info();
		
		info += "\n\n" + Messages.get( SpiritBow.class, "stats",
				Math.round(augment.damageFactor(min())),
				Math.round(augment.damageFactor(max())),
				STRReq());
		
		if (STRReq() > Dungeon.hero.STR()) {
			info += " " + Messages.get(Weapon.class, "too_heavy");
		} else if (Dungeon.hero.STR() > STRReq()){
			info += " " + Messages.get(Weapon.class, "excess_str", Dungeon.hero.STR() - STRReq());
		}
		
		if (effectDesc( form ) != null) info += "\n\n" + effectDesc( form );
		if (canTransform( Dungeon.hero )) info += "\n\n" + Messages.get( SpiritBow.class, "power_info", formName( ofSubclass( Dungeon.hero ) ) )
				+ (canEvolve( Dungeon.hero ) ? "" : " " + Messages.get( SpiritBow.class, "power_later" ));
		if (canEvolve( Dungeon.hero ))    info += "\n\n" + Messages.get( SpiritBow.class, "evolve_info", formName( Form.ARCANE ) );

		switch (augment) {
			case SPEED:
				info += "\n\n" + Messages.get(Weapon.class, "faster");
				break;
			case DAMAGE:
				info += "\n\n" + Messages.get(Weapon.class, "stronger");
				break;
			case NONE:
		}

		if (enchantment != null && (cursedKnown || !enchantment.curse())){
			info += "\n\n" + Messages.capitalize(Messages.get(Weapon.class, "enchanted", enchantment.name()));
			if (enchantHardened) info += " " + Messages.get(Weapon.class, "enchant_hardened");
			info += " " + enchantment.desc();
		} else if (enchantHardened){
			info += "\n\n" + Messages.get(Weapon.class, "hardened_no_enchant");
		}
		
		if (cursed && isEquipped( Dungeon.hero )) {
			info += "\n\n" + Messages.get(Weapon.class, "cursed_worn");
		} else if (cursedKnown && cursed) {
			info += "\n\n" + Messages.get(Weapon.class, "cursed");
		} else if (!isIdentified() && cursedKnown){
			info += "\n\n" + Messages.get(Weapon.class, "not_cursed");
		}
		
		info += "\n\n" + Messages.get(MissileWeapon.class, "distance");
		
		return info;
	}
	
	@Override
	public int STRReq(int lvl) {
		return STRReq(1, lvl); //tier 1
	}
	
	//모드: 영혼의 마법궁은 영웅 레벨이 5 높은 것처럼 셈
	private int heroLevel(){
		return Dungeon.hero.lvl + (form == Form.ARCANE ? ARCANE_LEVELS : 0);
	}

	@Override
	public int min(int lvl) {
		int dmg = 1 + heroLevel()/5
				+ RingOfSharpshooting.levelDamageBonus(Dungeon.hero)
				+ (curseInfusionBonus ? 1 + heroLevel()/30 : 0)
				+ com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.bonus( this );   //책갈피: 활의 +1은 영웅 레벨 5와 같음
		return Math.max(0, dmg);
	}
	
	@Override
	public int max(int lvl) {
		int dmg = 6 + (int)(heroLevel()/2.5f)
				+ 2*RingOfSharpshooting.levelDamageBonus(Dungeon.hero)
				+ (curseInfusionBonus ? 2 + heroLevel()/15 : 0)
				+ 2*com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.bonus( this );
		return Math.max(0, dmg);
	}

	@Override
	public int targetingPos(Hero user, int dst) {
		return knockArrow().targetingPos(user, dst);
	}
	
	private int targetPos;
	
	@Override
	public int damageRoll(Char owner) {
		int damage = augment.damageFactor(super.damageRoll(owner));
		
		if (owner instanceof Hero) {
			int exStr = ((Hero)owner).STR() - STRReq();
			if (exStr > 0) {
				damage += Hero.heroDamageIntRange( 0, exStr );
			}
			//모드: 표적의 활은 힘의 10%, 영혼의 마법궁은 15%
			float sb = strBonus( (Hero) owner );
			if (sb > 0) damage += (int) sb + (Random.Float() < sb % 1f ? 1 : 0);
		}

		if (sniperSpecial){
			damage = Math.round(damage * (1f + sniperSpecialBonusDamage));

			switch (augment){
				case NONE:
					damage = Math.round(damage * 0.667f);
					break;
				case SPEED:
					damage = Math.round(damage * 0.5f);
					break;
				case DAMAGE:
					//as distance increases so does damage, capping at 3x:
					//1.20x|1.35x|1.52x|1.71x|1.92x|2.16x|2.43x|2.74x|3.00x
					int distance = Dungeon.level.distance(owner.pos, targetPos) - 1;
					float multiplier = Math.min(3f, 1.2f * (float)Math.pow(1.125f, distance));
					damage = Math.round(damage * multiplier);
					break;
			}
		}
		
		return damage;
	}
	
	@Override
	protected float baseDelay(Char owner) {
		if (sniperSpecial){
			switch (augment){
				case NONE: default:
					return 0f;
				case SPEED:
					return 1f;
				case DAMAGE:
					return 2f;
			}
		} else{
			return super.baseDelay(owner);
		}
	}

	@Override
	protected float speedMultiplier(Char owner) {
		float speed = super.speedMultiplier(owner);
		if (owner instanceof Hero && form == Form.WARDEN && onGrass( owner )) speed += GRASS_SPEED;   //모드: 생명의 활
		if (owner.buff(NaturesPower.naturesPowerTracker.class) != null){
			// +33% speed to +50% speed, depending on talent points
			speed += ((8 + ((Hero)owner).pointsInTalent(Talent.GROWING_POWER)) / 24f);
		}
		return speed;
	}

	@Override
	public int level() {
		int level = Dungeon.hero == null ? 0 : heroLevel()/5;
		if (curseInfusionBonus) level += 1 + level/6;
		return level + com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.bonus( this );
	}

	@Override
	public int buffedLvl() {
		//level isn't affected by buffs/debuffs
		return level();
	}
	
	@Override
	public boolean isUpgradable() {
		return false;
	}
	
	public SpiritArrow knockArrow(){
		return new SpiritArrow();
	}
	
	public class SpiritArrow extends MissileWeapon {
		
		{
			image = ItemSpriteSheet.SPIRIT_ARROW;

			hitSound = Assets.Sounds.HIT_ARROW;

			setID = 0;
		}

		public boolean arcane(){
			return form == Form.ARCANE;
		}

		public Form form(){
			return form;
		}

		@Override
		public int image() {
			switch (form){
				case SNIPER:  return ItemSpriteSheet.SNIPER_ARROW;
				case WARDEN:  return ItemSpriteSheet.WARDEN_ARROW;
				case THROWER: return ItemSpriteSheet.THROWER_ARROW;
				case ARCANE:  return ItemSpriteSheet.ARCANE_ARROW;
				default:      return super.image();
			}
		}

		//모드: 영혼의 마법궁의 화살은 적을 꿰뚫음. 겨눈 칸을 지나는 줄에서 보이는 적 가운데 가장 먼 적까지 날아가며 모두 맞힘
		private int aimed = -1;

		private int reach( Hero user, int dst ){
			return new Ballistica( user.pos, dst, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos;
		}

		private ArrayList<Integer> line( Hero user, int dst ){
			Ballistica b = new Ballistica( user.pos, dst, Ballistica.STOP_SOLID );
			int aim = reach( user, dst ), end = b.path.indexOf( aim );
			for (int i = 1; i <= b.dist; i++){
				int c = b.path.get( i );
				Char ch = Actor.findChar( c );
				if (ch != null && ch.alignment == Char.Alignment.ENEMY && Dungeon.level.heroFOV[c]) end = Math.max( end, i );
			}
			return new ArrayList<>( b.path.subList( Math.min( 1, end ), end + 1 ) );
		}

		//'투영' 마법부여로 벽 너머를 겨눌 때는 꿰뚫지 않음
		private boolean overWall( Hero user, int dst ){
			return reach( user, dst ) != dst && super.throwPos( user, dst ) == dst;
		}

		@Override
		public int targetingPos( Hero user, int dst ) {
			if (!arcane()) return super.targetingPos( user, dst );
			return overWall( user, dst ) ? dst : reach( user, dst );
		}

		@Override
		public int throwPos( Hero user, int dst ) {
			if (!arcane() || user.pos == dst) return super.throwPos( user, dst );
			if (overWall( user, dst )) return dst;
			ArrayList<Integer> l = line( user, dst );
			return l.isEmpty() ? reach( user, dst ) : l.get( l.size() - 1 );
		}

		//이번 화살이 나는 줄 (쏜 이 몸 가운데 → 마지막 적 몸 가운데). 화살·이펙트·맞는 순간이 모두 이 줄을 따름
		private PointF from, to;
		private final HashSet<Char> struck = new HashSet<>();
		private ArcaneBowFX.Pass pass;

		private void loose( final Hero user, int cell ){
			struck.clear();
			if (pass != null) pass.cancel();
			pass = null;
			Char last = Actor.findChar( cell );
			from = user.sprite.center();
			to = last != null && last != user && last.sprite != null ? last.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( cell );
			ArcaneBowFX.shot( from, to );

			//앞의 적들은 화살이 지나가는 바로 그 순간에 맞음
			final ArrayList<Char> foes = passed( user, cell );
			if (foes.isEmpty() || user.sprite.parent == null) return;
			float[] at = new float[foes.size()];
			Callback[] calls = new Callback[foes.size()];
			for (int i = 0; i < at.length; i++){
				final Char foe = foes.get( i );
				at[i] = foe.sprite == null ? 0 : ArcaneBowFX.reachTime( from, to, foe.sprite.center() );
				if (i > 0) at[i] = Math.max( at[i], at[i-1] );
				calls[i] = new Callback() {
					@Override
					public void call() {
						strike( user, foe );
					}
				};
			}
			pass = new ArcaneBowFX.Pass( at, calls );
			user.sprite.parent.add( pass );
		}

		//cell에 닿기 전에 화살이 꿰뚫고 지나가는 적
		private ArrayList<Char> passed( Hero user, int cell ){
			ArrayList<Char> foes = new ArrayList<>();
			if (aimed == -1 || user.pos == aimed || overWall( user, aimed )) return foes;
			for (int c : line( user, aimed )){
				if (c == cell) break;
				Char ch = Actor.findChar( c );
				if (ch != null && ch != user && ch.isAlive() && (c == aimed || ch.alignment == Char.Alignment.ENEMY)) foes.add( ch );
			}
			return foes;
		}

		private void strike( Hero user, Char ch ){
			if (ch == null || ch == user || !ch.isAlive() || !struck.add( ch )) return;
			curUser = user;
			shotFrom = from;
			shotTo = to;
			if (!user.shoot( ch, this )) Splash.at( ch.pos, 0xCC99FFFF, 1 );
			shotFrom = shotTo = null;
		}

		private void pierce( int cell ){
			if (pass != null) pass.cancel();
			pass = null;
			Hero user = curUser;
			for (Char ch : passed( user, cell )) strike( user, ch );      //혹시 아직 맞지 않은 적이 있으면
			strike( user, Actor.findChar( cell ) );
			if (struck.isEmpty()){
				parent = null;
				ArcaneBowFX.fizzle( from, to );
			}
			if (sniperSpecial && SpiritBow.this.augment != Augment.SPEED) sniperSpecial = false;
		}

		@Override
		public ArrayList<String> actions(Hero hero) {
			return new ArrayList<>();
		}

		@Override
		public String defaultAction() {
			return null;
		}

		@Override
		public int defaultQuantity() {
			return 1;
		}

		@Override
		public Emitter emitter() {
			if (arcane()) return ArcaneBowFX.trail();
			if (Dungeon.hero.buff(NaturesPower.naturesPowerTracker.class) != null && !sniperSpecial){
				Emitter e = new Emitter();
				e.pos(5, 5);
				e.fillTarget = false;
				e.pour(LeafParticle.GENERAL, 0.01f);
				return e;
			} else {
				return ArcaneBowFX.formTrail( form );
			}
		}

		@Override
		public int damageRoll(Char owner) {
			return SpiritBow.this.damageRoll(owner);
		}
		
		@Override
		public boolean hasEnchant(Class<? extends Enchantment> type, Char owner) {
			return SpiritBow.this.hasEnchant(type, owner);
		}
		
		@Override
		public int proc(Char attacker, Char defender, int damage) {
			return SpiritBow.this.proc(attacker, defender, damage);
		}
		
		@Override
		public float delayFactor(Char user) {
			return SpiritBow.this.delayFactor(user);
		}
		
		@Override
		public float accuracyFactor(Char owner, Char target) {
			if (sniperSpecial && SpiritBow.this.augment == Augment.DAMAGE){
				return Float.POSITIVE_INFINITY;
			} else {
				return super.accuracyFactor(owner, target);
			}
		}
		
		@Override
		public int STRReq(int lvl) {
			return SpiritBow.this.STRReq();
		}

		private int splashColor(){
			switch (form){
				case SNIPER:  return 0xCCC8D6E4;
				case WARDEN:  return 0xCC7CD860;
				case THROWER: return 0xCCF04C40;
				default:      return 0xCC99FFFF;
			}
		}

		@Override
		protected void onThrow( int cell ) {
			if (arcane()){
				pierce( cell );
				return;
			}
			Char enemy = Actor.findChar( cell );
			if (enemy == null || enemy == curUser) {
				parent = null;
				Splash.at( cell, splashColor(), 1 );
			} else {
				if (!curUser.shoot( enemy, this )) {
					Splash.at(cell, splashColor(), 1);
				}
				if (sniperSpecial && SpiritBow.this.augment != Augment.SPEED) sniperSpecial = false;
			}
		}

		@Override
		public Item split(int amount) {
			return null;
		}

		@Override
		public void throwSound() {
			if (arcane()){
				Sample.INSTANCE.play( Assets.Sounds.ATK_SPIRITBOW, 1, Random.Float( 0.72f, 0.84f ) );
				Sample.INSTANCE.play( Assets.Sounds.RAY, 0.3f, Random.Float( 1.3f, 1.5f ) );
				return;
			}
			Sample.INSTANCE.play( Assets.Sounds.ATK_SPIRITBOW, 1, Random.Float(0.87f, 1.15f) );
		}

		int flurryCount = -1;
		Actor flurryActor = null;

		@Override
		public void cast(final Hero user, final int dst) {
			aimed = dst;
			final int cell = throwPos( user, dst );
			SpiritBow.this.targetPos = cell;
			if (arcane()) loose( user, cell );
			if (sniperSpecial && SpiritBow.this.augment == Augment.SPEED){
				if (flurryCount == -1) flurryCount = 3;
				
				final Char enemy = Actor.findChar( cell );
				
				if (enemy == null){
					if (user.buff(Talent.LethalMomentumTracker.class) != null){
						user.buff(Talent.LethalMomentumTracker.class).detach();
						user.next();
					} else {
						user.spendAndNext(castDelay(user, cell));
					}
					sniperSpecial = false;
					flurryCount = -1;

					if (flurryActor != null){
						flurryActor.next();
						flurryActor = null;
					}
					return;
				}

				QuickSlotButton.target(enemy);
				
				user.busy();
				
				throwSound();

				user.sprite.zap(cell);
				((MissileSprite) user.sprite.parent.recycle(MissileSprite.class)).
						reset(user.sprite.center(),
								//모드: 마법궁과 변형한 활은 이펙트와 같은 줄로
								arcane() ? new PointF( to.x, to.y ) : BowFX.has( form ) && enemy.sprite != null ? enemy.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( cell ),
								this,
								new Callback() {
									@Override
									public void call() {
										if (enemy.isAlive()) {
											curUser = user;
											onThrow(cell);
										}

										flurryCount--;
										if (flurryCount > 0){
											Actor.add(new Actor() {

												{
													actPriority = VFX_PRIO-1;
												}

												@Override
												protected boolean act() {
													flurryActor = this;
													int target = QuickSlotButton.autoAim(enemy, SpiritArrow.this);
													if (target == -1) target = cell;
													cast(user, target);
													Actor.remove(this);
													return false;
												}
											});
											curUser.next();
										} else {
											if (user.buff(Talent.LethalMomentumTracker.class) != null){
												user.buff(Talent.LethalMomentumTracker.class).detach();
												user.next();
											} else {
												user.spendAndNext(castDelay(user, cell));
											}
											sniperSpecial = false;
											flurryCount = -1;
										}

										if (flurryActor != null){
											flurryActor.next();
											flurryActor = null;
										}
									}
								});
				
			} else {

				if (user.hasTalent(Talent.SEER_SHOT)
						&& user.buff(Talent.SeerShotCooldown.class) == null){
					int shotPos = throwPos(user, dst);
					if (Actor.findChar(shotPos) == null) {
						RevealedArea a = Buff.affect(user, RevealedArea.class, 5 * user.pointsInTalent(Talent.SEER_SHOT));
						a.depth = Dungeon.depth;
						a.branch = Dungeon.branch;
						a.pos = shotPos;
						Buff.affect(user, Talent.SeerShotCooldown.class, 20f);
					}
				}

				Char first = arcane() ? Actor.findChar( targetingPos( user, dst ) ) : null;
				super.cast(user, dst);
				//모드: 꿰뚫고 지나간 뒤의 적이 아니라 겨눈 적을 계속 겨눔
				if (first != null && first != user) QuickSlotButton.target( first );
			}
		}
	}
	
	private CellSelector.Listener shooter = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer target ) {
			if (target != null) {
				knockArrow().cast(curUser, target);
			}
		}
		@Override
		public String prompt() {
			return Messages.get(SpiritBow.class, "prompt");
		}
	};
}
