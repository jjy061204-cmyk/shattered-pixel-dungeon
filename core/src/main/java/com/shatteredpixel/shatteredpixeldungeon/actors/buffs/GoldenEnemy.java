/*
 * Shattered Pixel Dungeon 모드: 황금 몹 (모든 영웅·모든 게임)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Bee;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Ghoul;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mimic;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Piranha;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Statue;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Swarm;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.NPC;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//황금 몹: 층을 만들 때 매우 낮은 확률(1/160)로 금빛으로 빛나는 적이 나옴.
// - 받는 피해 절반(단단함), 영웅을 보면 달아남(구석에 몰리면 맞서 싸움)
// - 쓰러뜨리면 많은 금화 + 경험치(다음 레벨까지의 35%) + 좋은 물건 하나
//   (+2~3 무기 · +2~3 갑옷 · 도박사 5성 장비 · 유물 중 하나, 저주 없음)
//챔피언과 같은 틀(ChampionEnemy)을 써서 빛무리·정보 창에 표시됨. 챔피언이면 황금 몹이 되지 않음
public class GoldenEnemy extends ChampionEnemy {

	public static final float CHANCE = 1f / 160f;
	public static final int COLOR = 0xFFD84A;

	{
		color = COLOR;
		rays = 6;
	}

	public static void roll( Mob m ){
		boolean yes = Random.Float() < CHANCE;
		if (!yes || m == null) return;
		if (!m.buffs( ChampionEnemy.class ).isEmpty()) return;
		if (Char.hasProp( m, Char.Property.BOSS ) || Char.hasProp( m, Char.Property.MINIBOSS )
				|| Char.hasProp( m, Char.Property.IMMOVABLE )) return;
		if (m instanceof Mimic || m instanceof Statue || m instanceof Piranha || m instanceof Swarm
				|| m instanceof Ghoul || m instanceof Bee || m instanceof NPC) return;
		if (m.maxLvl <= 0) return;
		Buff.affect( m, GoldenEnemy.class );
	}

	@Override
	public float damageTakenFactor() {
		return 0.5f;
	}

	@Override
	public float evasionAndAccuracyFactor() {
		return 1.2f;
	}

	//영웅을 쫓는 대신 달아남
	@Override
	public boolean act() {
		if (target instanceof Mob && target.alignment == Char.Alignment.ENEMY){
			Mob m = (Mob) target;
			if (m.state == m.HUNTING) m.state = m.FLEEING;
		}
		spend( TICK );
		return true;
	}

	@Override
	public void fx( boolean on ) {
		super.fx( on );
		if (on && target.sprite != null) target.sprite.emitter().burst( Speck.factory( Speck.STAR ), 3 );
	}

	//쓰러질 때(Mob.destroy)와 아군으로 돌아설 때(AllyBuff.affectAndLoot) 한 번씩 부름. 버프는 이미 걷혔을 수 있으므로 fellGolden으로 물음
	public static void onDeath( Mob m ){
		if (!m.fellGolden) return;
		m.fellGolden = false;
		Hero hero = Dungeon.hero;
		int depth = Math.max( 1, Dungeon.depth );

		int gold = Math.round( (60 + 40 * depth) * Random.Float( 0.8f, 1.2f ) );
		Dungeon.level.drop( new Gold( gold ), m.pos ).sprite.drop();

		Item reward = reward();
		if (reward != null) Dungeon.level.drop( reward, m.pos ).sprite.drop();

		if (hero != null && hero.isAlive()){
			int exp = Math.max( 10, Math.round( hero.maxExp() * 0.35f ) );
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( exp ),
					com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText.EXPERIENCE );
			hero.earnExp( exp, GoldenEnemy.class );
		}
		if (m.sprite != null) m.sprite.emitter().burst( Speck.factory( Speck.COIN ), 16 );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.7f );
		GLog.p( Messages.get( GoldenEnemy.class, "slain" ) );
	}

	private static Item reward(){
		switch (Random.Int( 4 )){
			case 0: default:
				return cleanUp( Generator.randomWeapon() );
			case 1:
				return cleanUp( Generator.randomArmor() );
			case 2:
				return Gacha.gear5( Random.element( Gacha.FIVE_GEAR ) );
			case 3:
				Item a = Generator.randomArtifact();
				if (a == null) return cleanUp( Generator.randomWeapon() );
				a.cursed = false;
				return a;
		}
	}

	private static Item cleanUp( Item it ){
		if (it == null) return null;
		int lvl = Random.IntRange( 2, 3 );
		if (it instanceof Weapon){
			Weapon w = (Weapon) it;
			if (w.hasCurseEnchant()) w.enchant( null );
			w.cursed = false;
			w.level( 0 );
			w.upgrade( lvl );
		} else if (it instanceof Armor){
			Armor a = (Armor) it;
			if (a.hasCurseGlyph()) a.inscribe( null );
			a.cursed = false;
			a.level( 0 );
			a.upgrade( lvl );
		}
		it.identify();
		return it;
	}
}
